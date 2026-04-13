"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

import os

try:
    from src.recommender import load_songs, recommend_songs
except ImportError:
    from recommender import load_songs, recommend_songs

CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "songs.csv")


PROFILES = {
    "Chill Lofi": {
        "genre":            "lofi",
        "mood":             "chill",
        "energy":           0.40,
        "acousticness":     0.75,
        "speechiness":      0.04,
        "instrumentalness": 0.80,
    },
    "High-Energy Hip-Hop": {
        "genre":            "hip-hop",
        "mood":             "intense",
        "energy":           0.92,
        "acousticness":     0.05,
        "speechiness":      0.28,
        "instrumentalness": 0.00,
    },
    "Deep Intense Rock": {
        "genre":            "rock",
        "mood":             "intense",
        "energy":           0.91,
        "acousticness":     0.10,
        "speechiness":      0.06,
        "instrumentalness": 0.01,
    },
    "Late Night Melancholy": {
        "genre":            "indie",
        "mood":             "melancholy",
        "energy":           0.50,
        "acousticness":     0.50,
        "speechiness":      0.05,
        "instrumentalness": 0.10,
    },
    "Dreamy Instrumental": {
        "genre":            "classical",
        "mood":             "dreamy",
        "energy":           0.20,
        "acousticness":     0.95,
        "speechiness":      0.03,
        "instrumentalness": 0.95,
    },
}


def print_recommendations(label: str, user_prefs: dict, songs: list, k: int = 3) -> None:
    """Print a labeled recommendation block for one user profile."""
    print(f"\n{'=' * 40}")
    print(f"  {label}")
    print(f"{'=' * 40}")
    for key, value in user_prefs.items():
        print(f"  {key:<20} {value}")
    print()

    recommendations = recommend_songs(user_prefs, songs, k=k)
    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        print(f"  #{rank}  {song['title']} by {song['artist']}")
        print(f"       Score : {score:.2f} / 7.00")
        print(f"       Genre : {song['genre']}  |  Mood: {song['mood']}")
        for reason in explanation.split(" | "):
            print(f"       + {reason}")
        print(f"  {'-' * 36}")


ADVERSARIAL_PROFILES = {
    # Contradictory: high energy songs are never melancholy in this catalog
    "Energetic but Sad": {
        "genre":            "rock",
        "mood":             "melancholy",
        "energy":           0.95,
        "acousticness":     0.10,
        "speechiness":      0.06,
        "instrumentalness": 0.01,
    },
    # Ghost genre: no song in the catalog is reggae — genre bonus never fires
    "Ghost Genre (Reggae)": {
        "genre":            "reggae",
        "mood":             "chill",
        "energy":           0.50,
        "acousticness":     0.60,
        "speechiness":      0.05,
        "instrumentalness": 0.30,
    },
    # Impossible combo: wants acoustic texture AND rap-level speechiness
    "Acoustic Rapper": {
        "genre":            "folk",
        "mood":             "intense",
        "energy":           0.85,
        "acousticness":     0.90,
        "speechiness":      0.35,
        "instrumentalness": 0.00,
    },
    # Perfectly average: every numeric feature at 0.5 — ranking falls to genre/mood alone
    "Perfectly Average": {
        "genre":            "synthwave",
        "mood":             "moody",
        "energy":           0.50,
        "acousticness":     0.50,
        "speechiness":      0.50,
        "instrumentalness": 0.50,
    },
    # Mood only: no numeric keys — tests whether missing keys let bad matches float up
    "Mood Only (no numeric prefs)": {
        "genre":            "jazz",
        "mood":             "intense",
    },
}


def main() -> None:
    songs = load_songs(CSV_PATH)
    print(f"Loaded {len(songs)} songs from catalog.")

    print("\n\n>>> STANDARD PROFILES")
    for label, prefs in PROFILES.items():
        print_recommendations(label, prefs, songs, k=5)

    print("\n\n>>> ADVERSARIAL PROFILES")
    for label, prefs in ADVERSARIAL_PROFILES.items():
        print_recommendations(label, prefs, songs, k=5)


if __name__ == "__main__":
    main()
