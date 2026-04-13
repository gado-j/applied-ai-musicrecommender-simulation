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


def main() -> None:
    songs = load_songs(CSV_PATH)
    print(f"Loaded {len(songs)} songs from catalog.\n")

    user_prefs = {
        "genre":            "lofi",
        "mood":             "chill",
        "energy":           0.40,
        "acousticness":     0.75,
        "speechiness":      0.04,
        "instrumentalness": 0.80,
    }

    print("User Profile")
    print("-" * 40)
    for key, value in user_prefs.items():
        print(f"  {key:<20} {value}")
    print()

    recommendations = recommend_songs(user_prefs, songs, k=5)

    print("Top Recommendations")
    print("=" * 40)
    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        print(f"#{rank}  {song['title']} by {song['artist']}")
        print(f"    Score : {score:.2f} / 7.00")
        print(f"    Genre : {song['genre']}  |  Mood: {song['mood']}")
        for reason in explanation.split(" | "):
            print(f"    + {reason}")
        print("-" * 40)


if __name__ == "__main__":
    main()
