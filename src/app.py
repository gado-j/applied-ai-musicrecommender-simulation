"""Streamlit interface for song-led music discovery and listening trails."""

from html import escape

import altair as alt
import streamlit as st
from openai import APIConnectionError, AuthenticationError, RateLimitError
from spotipy.exceptions import SpotifyException

try:
    from src.discovery import MODES, discover_from_profile, infer_vibe
    from src.genre_space import BY_NAME, FAMILY_COLORS, GENRE_NAMES, NODES, nearby_genres
    from src.openai_client import describe_rate_limit
    from src.spotify import find_spotify_track
    from src.trails import build_trail
except ImportError:
    from discovery import MODES, discover_from_profile, infer_vibe
    from genre_space import BY_NAME, FAMILY_COLORS, GENRE_NAMES, NODES, nearby_genres
    from openai_client import describe_rate_limit
    from spotify import find_spotify_track
    from trails import build_trail


st.set_page_config(page_title="VibeMatch | Listening Trails", page_icon="✦", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1210px; padding-top: 1.5rem;}
.hero {padding: 25px 30px; border-radius: 20px; background: radial-gradient(circle at 84% 12%,#406f81 0%,transparent 31%),linear-gradient(110deg,#282146,#17344a 62%,#254f42); margin-bottom: 20px; box-shadow: 0 20px 45px #0e142431;}
.hero h1 {margin: 2px 0 0; font-size: 2.5rem; color: #fff; letter-spacing: -.035em;}
.hero p {margin: 8px 0 0; color: #d7d9ea;}
.kicker {color: #a9e8dc; letter-spacing: .15em; text-transform: uppercase; font-size: .75rem; font-weight: 700;}
.trail-intro {color: #8f9bb3; margin: -8px 0 12px;}
div[class*="st-key-trail_node_"] {background: #1b2337; border: 1px solid #39445d; border-radius: 16px; min-height: 192px; padding: 15px 16px 12px; box-shadow: 0 12px 24px #10152524;}
div[class*="st-key-trail_node_selected_"] {background: linear-gradient(155deg,#2a3755,#213d45); border-color: #8bdcca; box-shadow: 0 0 0 2px #8bdcca30,0 16px 35px #10152535;}
div[class*="st-key-trail_node_start"] {background: linear-gradient(145deg,#292745,#243951); border-color: #a1a9e9;}
div[class*="st-key-trail_node_"] .stButton button {background: #343e59; border: 1px solid #596782; color: #eef2ff; font-size: .78rem; min-height: 34px;}
div[class*="st-key-trail_node_selected_"] .stButton button {background: #3d746f; border-color: #8bdcca; color: #f7fffd;}
.trail-node-copy {min-height: 105px; display: flex; flex-direction: column; gap: 9px;}
.trail-node-copy small {color: #a9b6d0; font-size: .66rem; letter-spacing: .13em; font-weight: 700;}
.trail-node-copy strong {color: #f4f5ff; font-size: 1.18rem; font-weight: 650; line-height: 1.15; overflow-wrap: anywhere;}
.trail-node-copy span {color: #c1c9d8; font-size: .77rem; line-height: 1.35;}
.trail-node-copy.start strong {font-size: 1.35rem;}
.trail-arrow {font-size: 1.8rem; color: #84b7bb; text-align: center; line-height: 4.5;}
.trail-focus {background: linear-gradient(105deg,#202d46,#1b3840); border: 1px solid #496a75; border-radius: 16px; padding: 19px 23px; min-height: 150px; margin-top: 15px;}
.trail-focus small,.trail-route-summary small {display: block; color: #95e0d3; font-size: .66rem; letter-spacing: .14em; font-weight: 750; margin-bottom: 8px;}
.trail-focus strong {display: block; color: #fff; font-size: 1.65rem; letter-spacing: -.02em; margin-bottom: 5px;}
.trail-focus span {display: block; color: #cbd6e2; font-size: .87rem; line-height: 1.4;}
.trail-route-summary {background: #20263c; border: 1px solid #444b69; border-radius: 16px; padding: 19px 22px; min-height: 150px; margin-top: 15px;}
.trail-route-summary div {display: flex; gap: 10px; align-items: center; flex-wrap: wrap; color: #f2f3ff; font-size: 1rem;}
.trail-route-summary b {font-weight: 650;}
.trail-route-summary i {font-style: normal; color: #a7e9db; font-size: 1.35rem;}
.trail-route-summary span {display: block; margin-top: 12px; color: #aebbd0; font-size: .76rem;}
.trail-footnote {color: #9eaac0; font-size: .75rem; margin-top: 9px;}
@media (max-width: 760px) {.trail-arrow {line-height: 1; transform: rotate(90deg);} div[class*="st-key-trail_node_"] {min-height: 145px;}}
</style>
<div class="hero"><div class="kicker">One sound leads to another</div><h1>✦ VibeMatch</h1>
<p>Explore a sound. Add your songs. Find where your vibe goes next.</p></div>
""", unsafe_allow_html=True)

for key, default in {
    "input_songs": [], "discovery_result": None, "selected_genres": [],
    "profile_summary": "", "energy": 50, "electronic": 50,
    "feedback": {}, "shown_songs": [], "map_pick": None,
    "pending_genre": None, "pending_anchor": None, "trail_anchor": "trip-hop",
    "trail_stage": "Step sideways", "explore_view": "Listening trail",
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# Form and chart actions can arrive after the trail selector is rendered.
# Apply their anchor changes at the start of the next run, before keyed widgets.
if st.session_state.pending_anchor:
    st.session_state.trail_anchor = st.session_state.pending_anchor
    st.session_state.pending_anchor = None
if st.session_state.pending_genre:
    name = st.session_state.pending_genre
    if name not in st.session_state.selected_genres and len(st.session_state.selected_genres) < 4:
        st.session_state.selected_genres = [*st.session_state.selected_genres, name]
    st.session_state.trail_anchor = name
    st.session_state.pending_genre = None


def reset_taste():
    st.session_state.selected_genres = []
    st.session_state.profile_summary = ""
    st.session_state.energy = 50
    st.session_state.electronic = 50
    # The trail can be chosen before songs are added, so a seed edit must not
    # erase that route. Only the inferred taste/results are now stale.
    st.session_state.discovery_result = None
    st.session_state.feedback = {}
    st.session_state.shown_songs = []
    st.session_state.map_pick = None


def sync_trail_anchor():
    if st.session_state.selected_genres:
        st.session_state.trail_anchor = st.session_state.selected_genres[0]


def show_error(error):
    if isinstance(error, RateLimitError):
        st.error(describe_rate_limit(error))
    elif isinstance(error, AuthenticationError):
        st.error("The OpenAI API key is invalid. Check the local .env file.")
    elif isinstance(error, APIConnectionError):
        st.error("OpenAI couldn't be reached. Check your connection and try again.")
    elif isinstance(error, SpotifyException):
        st.error("Spotify couldn't complete the search. Try again in a moment.")
    elif isinstance(error, OSError):
        st.error(str(error))
    else:
        st.error("Discovery failed. Please try again.")


st.subheader("01 / Explore your next turn")
st.markdown('<div class="trail-intro">Choose a route first. Add your songs below when you are ready to make it personal.</div>', unsafe_allow_html=True)
st.radio("Explore by", ["Listening trail", "Sound constellation"], horizontal=True, key="explore_view")

trail_choice = None
if st.session_state.explore_view == "Listening trail":
    trail_intro, trail_control = st.columns([1.5, 1], gap="large", vertical_alignment="bottom")
    with trail_intro:
        st.caption("One sound leads to another. Follow a close connection, move sideways, or take a wider leap.")
    with trail_control:
        st.selectbox("Start this trail at", GENRE_NAMES, key="trail_anchor")
    trail = build_trail(st.session_state.trail_anchor)
    selected = next(choice for choice in trail["choices"]
                    if choice["stage"] == st.session_state.trail_stage)
    route_columns = st.columns([1.25, .13, 1.25, .13, 1.25, .13, 1.25],
                               gap="small", vertical_alignment="center")
    with route_columns[0]:
        with st.container(key="trail_node_start"):
            st.markdown(
                '<div class="trail-node-copy start"><small>✦ START HERE</small><strong>'
                + escape(trail["start"]) + '</strong><span>'
                + escape(BY_NAME[trail["start"]].note) + '</span></div>',
                unsafe_allow_html=True,
            )
    for index, choice in enumerate(trail["choices"]):
        with route_columns[2 * index + 1]:
            st.markdown('<div class="trail-arrow" aria-hidden="true">→</div>',
                        unsafe_allow_html=True)
        column = route_columns[2 * index + 2]
        with column:
            selected_here = st.session_state.trail_stage == choice["stage"]
            state = "selected" if selected_here else "idle"
            stage_slug = choice["stage"].lower().replace(" ", "_")
            with st.container(key=f"trail_node_{state}_{stage_slug}"):
                st.markdown(
                    '<div class="trail-node-copy"><small>'
                    + escape(choice["stage"].upper()) + '</small><strong>'
                    + escape(choice["genre"]) + '</strong><span>'
                    + escape(BY_NAME[choice["genre"]].note) + '</span></div>',
                    unsafe_allow_html=True,
                )
                if st.button("Selected ✓" if selected_here else "Take this turn →",
                             key="trail_" + choice["stage"], use_container_width=True):
                    st.session_state.trail_stage = choice["stage"]
                    st.rerun()
    focus, route_summary = st.columns([1.35, 1], gap="medium")
    with focus:
        st.markdown(
            '<div class="trail-focus"><small>YOUR NEXT TURN · '
            + escape(selected["stage"].upper()) + '</small><strong>'
            + escape(selected["genre"]) + '</strong><span>'
            + escape(selected["explanation"]) + '</span></div>',
            unsafe_allow_html=True,
        )
    with route_summary:
        st.markdown(
            '<div class="trail-route-summary"><small>YOUR ROUTE</small><div><b>'
            + escape(trail["start"]) + '</b><i>→</i><b>'
            + escape(selected["genre"]) + '</b></div><span>Discovery lens: '
            + escape(selected["mode"]) + '</span></div>',
            unsafe_allow_html=True,
        )
    st.markdown('<div class="trail-footnote">Original editorial connections—not measured audio features or Spotify genre classifications.</div>', unsafe_allow_html=True)
    mode = selected["mode"]
    trail_choice = {"start": trail["start"], "genre": selected["genre"]}
else:
    st.caption("An original 36-style constellation. Left = atmospheric · right = rhythmic · bottom = organic · top = electronic. Click a point to add it to your vibe.")
    chosen = set(st.session_state.selected_genres)
    points = [
        {"genre": node.name, "family": node.family, "x": node.x, "y": node.y,
         "note": node.note, "size": 270 if node.name in chosen else 120,
         "outline": "#FFFFFF" if node.name in chosen else FAMILY_COLORS[node.family]}
        for node in NODES
    ]
    pick = alt.selection_point(fields=["genre"], on="click", name="pick")
    base = alt.Chart(alt.Data(values=points)).encode(
        x=alt.X("x:Q", scale=alt.Scale(domain=[0, 102]), axis=alt.Axis(title="Atmospheric  ←  →  Rhythmic", grid=False, tickCount=0)),
        y=alt.Y("y:Q", scale=alt.Scale(domain=[0, 103]), axis=alt.Axis(title="Organic  ←  →  Electronic", grid=False, tickCount=0)),
        tooltip=[alt.Tooltip("genre:N", title="Microgenre"), alt.Tooltip("note:N", title="Sound"), alt.Tooltip("family:N", title="Family")],
    )
    circles = base.mark_circle(opacity=0.92, strokeWidth=2).encode(
        color=alt.Color("family:N", scale=alt.Scale(domain=list(FAMILY_COLORS), range=list(FAMILY_COLORS.values())), legend=alt.Legend(orient="bottom", title=None, columns=3)),
        size=alt.Size("size:Q", scale=None, legend=None),
        stroke=alt.Stroke("outline:N", scale=None, legend=None),
    ).add_params(pick)
    chart = circles.properties(height=445).configure_view(stroke=None).configure_axis(labelColor="#A7ADC2", titleColor="#BFC4D5")
    chart_state = st.altair_chart(chart, use_container_width=True, key="genre_map", on_select="rerun", selection_mode="pick")
    picked = chart_state.selection.get("pick", []) if chart_state else []
    if picked:
        name = picked[0].get("genre") if isinstance(picked[0], dict) else None
        if name and name != st.session_state.map_pick:
            st.session_state.map_pick = name
            st.session_state.pending_genre = name
            st.rerun()
    st.caption("An original visual guide—not Every Noise's genre dataset or positions.")
    mode = st.radio("How far should we travel?", list(MODES), horizontal=True, index=1)

st.divider()
st.subheader("02 / Make the trail yours")
left, right = st.columns([1, 1.25], gap="large")
with left:
    st.markdown("#### Add your starting songs")
    st.caption("Add up to five songs you love. Spotify verifies each track.")
    with st.form("add_song_form", clear_on_submit=True):
        title = st.text_input("Song title")
        artist = st.text_input("Artist name")
        add_song = st.form_submit_button("+ Add song")
    if add_song and title.strip() and artist.strip():
        if len(st.session_state.input_songs) >= 5:
            st.warning("You can add up to five songs.")
        else:
            with st.spinner("Checking Spotify..."):
                try:
                    track = find_spotify_track(title, artist)
                except (SpotifyException, OSError) as error:
                    show_error(error)
                else:
                    if track is None:
                        st.error("I couldn't verify that title and artist on Spotify. Check the spelling.")
                    elif any(song.get("id") == track["id"] for song in st.session_state.input_songs):
                        st.info("That song is already in your list.")
                    else:
                        track["input_title"] = title.strip()
                        track["input_artist"] = artist.strip()
                        st.session_state.input_songs.append(track)
                        reset_taste()
                        st.success(f"Added: {track['title']} by {track['artist']}")
    for index, song in enumerate(st.session_state.input_songs):
        label_col, remove_col = st.columns([5, 1])
        label_col.write(f"{index + 1}. {song['title']} — {song['artist']}")
        if remove_col.button("×", key=f"remove_{index}", help="Remove song"):
            st.session_state.input_songs.pop(index)
            reset_taste()
            st.rerun()
    direction = st.text_area("A direction, if you have one", placeholder="Late-night drive, but dreamier…", max_chars=240)
    if st.button("✦ Read my vibe", disabled=not st.session_state.input_songs, type="primary"):
        with st.spinner("Finding the thread between your songs..."):
            try:
                profile = infer_vibe(st.session_state.input_songs, direction)
            except Exception as error:
                show_error(error)
            else:
                st.session_state.profile_summary = profile["summary"]
                st.session_state.selected_genres = profile["microgenres"]
                st.session_state.energy = profile["energy"]
                st.session_state.electronic = profile["electronic"]
                if profile["microgenres"]:
                    st.session_state.pending_anchor = profile["microgenres"][0]
                st.session_state.discovery_result = None
                st.rerun()
    st.caption("The trail is free to explore. AI profiling and song generation need OpenAI API credits.")

with right:
    st.markdown("#### Shape the vibe")
    st.caption("The AI profile is just a hypothesis. Edit it or build one yourself.")
    st.text_input("Your vibe in a sentence", key="profile_summary", placeholder="Warm, wistful grooves with a nocturnal edge")
    st.multiselect("Microgenres", GENRE_NAMES, key="selected_genres", max_selections=4,
                   placeholder="Choose up to four sounds", on_change=sync_trail_anchor)
    if st.session_state.selected_genres:
        st.caption("Nearby paths: " + " · ".join(nearby_genres(st.session_state.selected_genres, count=4)))
    slider_a, slider_b = st.columns(2)
    slider_a.slider("Energy · calm → intense", 0, 100, key="energy")
    slider_b.slider("Texture · organic → electronic", 0, 100, key="electronic")

st.divider()
st.subheader("03 / Find the songs")
if st.button("Find my next songs", type="primary", disabled=not st.session_state.input_songs):
    profile = {"summary": st.session_state.profile_summary,
               "microgenres": st.session_state.selected_genres,
               "energy": st.session_state.energy, "electronic": st.session_state.electronic}
    with st.spinner("Tracing the route and verifying songs on Spotify..."):
        try:
            result = discover_from_profile(
                st.session_state.input_songs, profile, mode,
                feedback=list(st.session_state.feedback.values()),
                previous=st.session_state.shown_songs,
                trail_choice=trail_choice,
            )
        except Exception as error:
            show_error(error)
        else:
            st.session_state.discovery_result = result
            st.session_state.shown_songs.extend(result["recommendations"])

result = st.session_state.discovery_result
if result:
    st.divider()
    st.subheader("04 / Songs for your route")
    if result.get("trail_genre"):
        st.caption(result["trail_start"] + " → " + result["trail_genre"])
    st.write(result["vibe"] or "A new path through your sound")
    if result["description"]:
        st.caption(result["description"])
    if result["bridges"] and result["mode"] != "Stay close":
        st.caption("Also exploring: " + " · ".join(result["bridges"]))
    matches = result["recommendations"]
    if not matches:
        st.info("No new suggested tracks could be verified. Try another turn or adjust your vibe.")
    for rank, song in enumerate(matches, 1):
        with st.container(border=True):
            st.markdown(f"**{rank:02d} · {song['title']}** — {song['artist']}")
            if song["reason"]:
                st.write(song["reason"])
            link_col, like_col, dislike_col = st.columns([3, 1, 1])
            link_col.link_button("Listen on Spotify ↗", song["spotify_url"])
            current = st.session_state.feedback.get(song["id"], {}).get("rating")
            for column, rating, label in ((like_col, "like", "♥ Like"), (dislike_col, "dislike", "× Pass")):
                if column.button(label + (" ✓" if current == rating else ""), key=f"{rating}_{song['id']}"):
                    if current == rating:
                        st.session_state.feedback.pop(song["id"], None)
                    else:
                        st.session_state.feedback[song["id"]] = {
                            "suggested_title": song["suggested_title"],
                            "suggested_artist": song["suggested_artist"],
                            "rating": rating,
                        }
                    st.rerun()
    st.caption("Likes, passes, and previously shown songs shape your next batch. Choose another turn to keep exploring.")
elif not st.session_state.input_songs:
    st.info("Explore a sample trail now. Add a song when you're ready to discover real tracks.")
