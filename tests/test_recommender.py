from src.recommender import (
    Song, UserProfile, Recommender,
    score_song, recommend_songs,
    get_confidence, check_profile_warnings,
)

# ── Fixtures ────────────────────────────────────────────────────────────────

POP_SONG = {
    "id": 1, "title": "Pop Hit", "artist": "Artist A",
    "genre": "pop", "mood": "happy",
    "energy": 0.80, "tempo_bpm": 120, "valence": 0.9, "danceability": 0.8,
    "acousticness": 0.20, "speechiness": 0.05, "instrumentalness": 0.01,
}

ROCK_SONG = {
    "id": 2, "title": "Rock Riff", "artist": "Artist B",
    "genre": "rock", "mood": "intense",
    "energy": 0.90, "tempo_bpm": 140, "valence": 0.5, "danceability": 0.6,
    "acousticness": 0.10, "speechiness": 0.04, "instrumentalness": 0.02,
}

CATALOG = [POP_SONG, ROCK_SONG]

POP_PREFS = {
    "genre": "pop", "mood": "happy",
    "energy": 0.80, "acousticness": 0.20,
    "speechiness": 0.05, "instrumentalness": 0.01,
}

# ── score_song tests ─────────────────────────────────────────────────────────

def test_score_song_perfect_match():
    score, reasons = score_song(POP_PREFS, POP_SONG)
    assert score == 7.0, f"Expected 7.0, got {score}"
    assert any("genre match" in r for r in reasons)
    assert any("mood match" in r for r in reasons)


def test_score_song_no_categorical_match():
    score, reasons = score_song(POP_PREFS, ROCK_SONG)
    # No genre or mood bonus — score comes from numeric proximity only (max 3.5)
    assert score < 3.5
    assert not any("genre match" in r for r in reasons)
    assert not any("mood match" in r for r in reasons)


def test_score_song_missing_numeric_keys():
    prefs = {"genre": "pop", "mood": "happy"}   # no numeric keys
    score, reasons = score_song(prefs, POP_SONG)
    assert score == 3.5   # genre (2.0) + mood (1.5) only
    assert len(reasons) == 2


# ── recommend_songs tests ────────────────────────────────────────────────────

def test_recommend_songs_correct_ranking():
    results = recommend_songs(POP_PREFS, CATALOG, k=2)
    assert len(results) == 2
    top_song, top_score, _ = results[0]
    assert top_song["genre"] == "pop"   # pop song must rank first
    assert top_score > results[1][1]    # scores must be descending


# ── get_confidence tests ─────────────────────────────────────────────────────

def test_get_confidence_levels():
    assert get_confidence(7.0)["level"] == "HIGH"    # 100%
    assert get_confidence(5.6)["level"] == "HIGH"    # 80%
    assert get_confidence(3.5)["level"] == "MEDIUM"  # 50%
    assert get_confidence(2.0)["level"] == "LOW"     # ~29%


# ── check_profile_warnings tests ─────────────────────────────────────────────

def test_check_profile_warnings_ghost_genre():
    prefs = {"genre": "reggae", "mood": "happy"}
    warnings = check_profile_warnings(prefs, CATALOG)
    assert len(warnings) == 1
    assert "reggae" in warnings[0]


def test_check_profile_warnings_no_issues():
    warnings = check_profile_warnings(POP_PREFS, CATALOG)
    assert warnings == []


# ── OOP Recommender (legacy stub tests) ──────────────────────────────────────

def make_small_recommender() -> Recommender:
    songs = [
        Song(id=1, title="Test Pop Track", artist="Test Artist",
             genre="pop", mood="happy", energy=0.8, tempo_bpm=120,
             valence=0.9, danceability=0.8, acousticness=0.2),
        Song(id=2, title="Chill Lofi Loop", artist="Test Artist",
             genre="lofi", mood="chill", energy=0.4, tempo_bpm=80,
             valence=0.6, danceability=0.5, acousticness=0.9),
    ]
    return Recommender(songs)


def test_recommend_returns_k_results():
    user = UserProfile(favorite_genre="pop", favorite_mood="happy",
                       target_energy=0.8, likes_acoustic=False)
    rec = make_small_recommender()
    assert len(rec.recommend(user, k=2)) == 2


def test_explain_recommendation_returns_string():
    user = UserProfile(favorite_genre="pop", favorite_mood="happy",
                       target_energy=0.8, likes_acoustic=False)
    rec = make_small_recommender()
    explanation = rec.explain_recommendation(user, rec.songs[0])
    assert isinstance(explanation, str) and explanation.strip() != ""
