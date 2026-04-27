import os
import sys
import streamlit as st

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    from src.spotify import search_track, build_profile_from_tracks, CATALOG_GENRES, CATALOG_MOODS
    from src.agent import run_agentic_loop, DEFAULT_WEIGHTS
    from src.rag import get_rag_explanation, get_related_songs
    from src.recommender import load_songs, check_profile_warnings, get_confidence
except ImportError:
    from spotify import search_track, build_profile_from_tracks, CATALOG_GENRES, CATALOG_MOODS
    from agent import run_agentic_loop, DEFAULT_WEIGHTS
    from rag import get_rag_explanation, get_related_songs
    from recommender import load_songs, check_profile_warnings, get_confidence

CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "songs.csv")

CONF_COLOR = {"HIGH": "green", "MEDIUM": "orange", "LOW": "red"}

st.set_page_config(page_title="VibeMatch", page_icon="🎵", layout="centered")

st.title("VibeMatch")
st.caption("Enter songs you love — we'll find your best matches from our catalog.")

# ── Song Input ────────────────────────────────────────────────────────────────

st.subheader("Your Songs")
st.write("Add up to 5 songs. We'll use their audio features to build your taste profile.")

if "input_songs" not in st.session_state:
    st.session_state.input_songs = []

with st.form("add_song_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    title = col1.text_input("Song title")
    artist = col2.text_input("Artist name")
    submitted = st.form_submit_button("Add Song")

if submitted and title and artist:
    if len(st.session_state.input_songs) >= 5:
        st.warning("Maximum 5 songs reached.")
    else:
        with st.spinner(f"Looking up '{title}' by {artist} on Spotify..."):
            track = search_track(title, artist)
        if track:
            st.session_state.input_songs.append(track)
            st.success(f"Added: {track['title']} by {track['artist']}")
        else:
            st.error(f"Could not find '{title}' by {artist} on Spotify. Try a different spelling.")

if st.session_state.input_songs:
    st.write("**Songs added:**")
    for i, t in enumerate(st.session_state.input_songs):
        col1, col2 = st.columns([5, 1])
        col1.write(f"{i+1}. {t['title']} — {t['artist']}")
        if col2.button("Remove", key=f"remove_{i}"):
            st.session_state.input_songs.pop(i)
            st.rerun()

    st.divider()

    # ── Optional genre/mood override ─────────────────────────────────────────
    with st.expander("Override genre / mood (optional)"):
        st.caption("Your added songs already suggest a genre/mood automatically. Override here if you want.")
        genre_override = st.selectbox("Preferred genre", ["(auto-detect)"] + sorted(CATALOG_GENRES))
        mood_override  = st.selectbox("Preferred mood",  ["(auto-detect)"] + sorted(CATALOG_MOODS))

    # ── Run Recommendations ───────────────────────────────────────────────────
    if st.button("Find My Matches", type="primary"):
        catalog_songs = load_songs(CSV_PATH)
        tracks = st.session_state.input_songs

        existing_ids = {s["id"] for s in catalog_songs}
        extra_songs = [t for t in tracks if t.get("id") not in existing_ids]
        songs = catalog_songs + extra_songs

        profile = build_profile_from_tracks(tracks)

        if genre_override != "(auto-detect)":
            profile["genre"] = genre_override
        elif tracks and "genre" in tracks[0]:
            from collections import Counter
            profile["genre"] = Counter(t["genre"] for t in tracks).most_common(1)[0][0]

        if mood_override != "(auto-detect)":
            profile["mood"] = mood_override
        elif tracks and "mood" in tracks[0]:
            from collections import Counter
            profile["mood"] = Counter(t["mood"] for t in tracks).most_common(1)[0][0]

        st.info(f"Profile built — genre: **{profile.get('genre', 'none')}** | mood: **{profile.get('mood', 'none')}** | catalog size: **{len(songs)} songs** ({len(extra_songs)} added by you)")

        warnings = check_profile_warnings(profile, songs)
        if warnings:
            for w in warnings:
                st.warning(w)

        # ── Agentic Loop ──────────────────────────────────────────────────────
        with st.spinner("Running AI-powered matching (2 rounds)..."):
            try:
                result = run_agentic_loop(profile, tracks, songs, k=5)
            except Exception as e:
                st.error(f"Agentic loop failed: {e}")
                st.stop()

        # Build rank lookup for Round 1 to compute movement in Round 2
        round1_ranks = {r[0]["title"]: rank for rank, r in enumerate(result["round1"], 1)}

        # ── Round 1 ───────────────────────────────────────────────────────────
        st.subheader("Round 1 — Default Weights")
        st.caption("Initial recommendations using standard scoring weights.")
        for rank, (song, score, _) in enumerate(result["round1"], 1):
            conf = get_confidence(score)
            color = CONF_COLOR[conf["level"]]
            with st.container():
                st.markdown(f"**#{rank} {song['title']}** by {song['artist']}")
                col1, col2, col3 = st.columns(3)
                col1.metric("Score", f"{score:.2f} / 7.00")
                col2.markdown(f"**Confidence**<br>:{color}[{conf['level']}]", unsafe_allow_html=True)
                col3.metric("Genre / Mood", f"{song['genre']} / {song['mood']}")
                st.divider()

        # ── Claude Self-Assessment ────────────────────────────────────────────
        st.subheader("Claude Self-Assessment")
        st.info(f"**Analysis:** {result['analysis']}")

        col1, col2 = st.columns(2)
        with col1:
            st.write("**Old Weights**")
            for k, v in result["old_weights"].items():
                st.write(f"- {k}: {v}")
        with col2:
            st.write("**Adjusted Weights**")
            for k, v in result["new_weights"].items():
                diff = round(v - result["old_weights"].get(k, 0), 2)
                arrow = f" (+{diff})" if diff > 0 else (f" ({diff})" if diff < 0 else "")
                st.write(f"- {k}: {v}{arrow}")

        # ── Round 2 ───────────────────────────────────────────────────────────
        st.subheader("Round 2 — Adjusted Weights")
        st.caption("Re-scored recommendations after Claude's self-assessment.")
        for rank, (song, score, _) in enumerate(result["round2"], 1):
            conf = get_confidence(score)
            color = CONF_COLOR[conf["level"]]
            prev_rank = round1_ranks.get(song["title"])
            if prev_rank is None:
                movement = " *(new)*"
            elif prev_rank > rank:
                movement = f" :green[↑ up from #{prev_rank}]"
            elif prev_rank < rank:
                movement = f" :red[↓ down from #{prev_rank}]"
            else:
                movement = ""
            with st.container():
                st.markdown(f"**#{rank} {song['title']}** by {song['artist']}{movement}")
                col1, col2, col3 = st.columns(3)
                col1.metric("Score", f"{score:.2f} / 7.00")
                col2.markdown(f"**Confidence**<br>:{color}[{conf['level']}]", unsafe_allow_html=True)
                col3.metric("Genre / Mood", f"{song['genre']} / {song['mood']}")
                st.divider()

        # ── Claude RAG Explanation ─────────────────────────────────────────────
        st.subheader("AI Recommendation (Claude)")
        with st.spinner("Generating personalized explanation..."):
            explanation = get_rag_explanation(profile, result["round2"])
        st.write(explanation)

        # ── Related Songs ──────────────────────────────────────────────────────
        st.divider()
        top_song = result["round2"][0][0]
        st.subheader(f"More like '{top_song['title']}'")
        st.caption("Songs outside our catalog that match your top result — powered by Claude.")
        with st.spinner("Finding related songs..."):
            related = get_related_songs(top_song, profile)

        # Strip any Claude-generated header line and render the rest
        lines = [l.strip() for l in related.strip().splitlines() if l.strip()]
        for line in lines:
            if not line.lower().startswith("song recommendation"):
                st.markdown(f"- {line}")

else:
    st.info("Add at least one song above to get started.")
