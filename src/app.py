"""Streamlit interface for steerable, song-led discovery."""

import altair as alt
import streamlit as st
from openai import APIConnectionError, AuthenticationError, RateLimitError
from spotipy.exceptions import SpotifyException

try:
    from src.discovery import MODES, discover_from_profile, infer_vibe
    from src.genre_space import FAMILY_COLORS, GENRE_NAMES, NODES, nearby_genres
    from src.openai_client import describe_rate_limit
    from src.spotify import find_spotify_track
except ImportError:
    from discovery import MODES, discover_from_profile, infer_vibe
    from genre_space import FAMILY_COLORS, GENRE_NAMES, NODES, nearby_genres
    from openai_client import describe_rate_limit
    from spotify import find_spotify_track


st.set_page_config(page_title="VibeMatch | Discover your sound", page_icon="✦", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1150px; padding-top: 2rem;}
.hero {padding: 24px 28px; border-radius: 22px; background: linear-gradient(115deg,#272047,#142a39 65%,#18382e); margin-bottom: 20px;}
.hero h1 {margin: 0; font-size: 2.5rem; color: #fff;}
.hero p {margin: 8px 0 0; color: #d7d9ea;}
.kicker {color: #a9e8dc; letter-spacing: .15em; text-transform: uppercase; font-size: .75rem; font-weight: 700;}
</style>
<div class="hero"><div class="kicker">A listening compass</div><h1>✦ VibeMatch</h1>
<p>Start with songs. Shape your sound. Follow a new path through music.</p></div>
""", unsafe_allow_html=True)

for key, default in {
    "input_songs": [], "discovery_result": None, "selected_genres": [],
    "profile_summary": "", "energy": 50, "electronic": 50,
    "feedback": {}, "shown_songs": [], "map_pick": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def reset_taste():
    st.session_state.selected_genres = []
    st.session_state.profile_summary = ""
    st.session_state.discovery_result = None
    st.session_state.feedback = {}
    st.session_state.shown_songs = []
    st.session_state.map_pick = None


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


left, right = st.columns([1, 1.55], gap="large")
with left:
    st.subheader("01 / Your starting points")
    st.caption("Add up to five songs you love. Spotify checks that each track exists.")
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
        with st.spinner("Listening for the thread between your songs..."):
            try:
                profile = infer_vibe(st.session_state.input_songs, direction)
            except Exception as error:
                show_error(error)
            else:
                st.session_state.profile_summary = profile["summary"]
                st.session_state.selected_genres = profile["microgenres"]
                st.session_state.energy = profile["energy"]
                st.session_state.electronic = profile["electronic"]
                st.session_state.discovery_result = None
                st.rerun()
    st.caption("No API credits? You can still shape a vibe manually below; generating songs needs OpenAI credits.")

with right:
    st.subheader("02 / The sound constellation")
    st.caption("Explore 36 editorial microgenres. Left = atmospheric · right = rhythmic · bottom = organic · top = electronic. Click a star to add it to your vibe.")
    chosen = set(st.session_state.selected_genres)
    points = [
        {"genre": node.name, "family": node.family, "x": node.x, "y": node.y,
         "note": node.note, "size": 250 if node.name in chosen else 100,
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
            if name not in st.session_state.selected_genres and len(st.session_state.selected_genres) < 4:
                st.session_state.selected_genres = [*st.session_state.selected_genres, name]
                st.rerun()
    st.caption("An original visual guide—not measured audio features, and not Every Noise's genre dataset.")

st.divider()
st.subheader("03 / Tune your vibe")
st.caption("This profile is a starting hypothesis, not a verdict. Change anything before searching.")
st.text_input("Your vibe in a sentence", key="profile_summary", placeholder="Warm, wistful grooves with a nocturnal edge")
st.multiselect("Microgenres", GENRE_NAMES, key="selected_genres", max_selections=4, placeholder="Pick up to four sounds from the constellation")
if st.session_state.selected_genres:
    st.caption("Nearby paths: " + " · ".join(nearby_genres(st.session_state.selected_genres, count=4)))
slider_a, slider_b = st.columns(2)
slider_a.slider("Energy · calm → intense", 0, 100, key="energy")
slider_b.slider("Texture · organic → electronic", 0, 100, key="electronic")
mode = st.radio("How far should we travel?", list(MODES), horizontal=True, index=1)
st.caption({
    "Stay close": "A familiar sound with new voices.",
    "Explore nearby": "Adjacent scenes with a clear connection.",
    "Surprise me": "A wider leap, with one thread back to your songs.",
}[mode])

if st.button("Find my next songs", type="primary", disabled=not st.session_state.input_songs):
    profile = {"summary": st.session_state.profile_summary,
               "microgenres": st.session_state.selected_genres,
               "energy": st.session_state.energy, "electronic": st.session_state.electronic}
    with st.spinner("Tracing a path and verifying songs on Spotify..."):
        try:
            result = discover_from_profile(
                st.session_state.input_songs, profile, mode,
                feedback=list(st.session_state.feedback.values()),
                previous=st.session_state.shown_songs,
            )
        except Exception as error:
            show_error(error)
        else:
            st.session_state.discovery_result = result
            st.session_state.shown_songs.extend(result["recommendations"])

result = st.session_state.discovery_result
if result:
    st.divider()
    st.subheader("04 / Your next constellation")
    st.write(result["vibe"] or "A new path through your sound")
    if result["description"]:
        st.caption(result["description"])
    if result["bridges"] and result["mode"] != "Stay close":
        st.caption("Exploring through: " + " · ".join(result["bridges"]))
    matches = result["recommendations"]
    if not matches:
        st.info("No new suggested tracks could be verified. Try another mode or adjust your vibe.")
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
    st.caption("Likes, passes, and previously shown songs shape your next batch. Change the mode or map, then search again.")
elif not st.session_state.input_songs:
    st.info("Add a song to start. Then explore the sound constellation and find your next songs.")
