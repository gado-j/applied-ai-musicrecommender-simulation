import csv
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        """Store the catalog of Song objects for use during recommendation."""
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """Return the top k Song objects ranked by match to the given UserProfile."""
        # TODO: Implement recommendation logic
        return self.songs[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """Return a plain-language string explaining why a song was recommended."""
        # TODO: Implement explanation logic
        return "Explanation placeholder"

def load_songs(csv_path: str) -> List[Dict]:
    """Read songs.csv and return a list of dicts with numeric fields cast to int or float."""
    songs = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            songs.append({
                "id":               int(row["id"]),
                "title":            row["title"],
                "artist":           row["artist"],
                "genre":            row["genre"],
                "mood":             row["mood"],
                "energy":           float(row["energy"]),
                "tempo_bpm":        int(row["tempo_bpm"]),
                "valence":          float(row["valence"]),
                "danceability":     float(row["danceability"]),
                "acousticness":     float(row["acousticness"]),
                "speechiness":      float(row["speechiness"]),
                "instrumentalness": float(row["instrumentalness"]),
            })
    return songs

def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Score one song against user preferences (max 7.0 pts) and return the score with reasons."""
    score = 0.0
    reasons = []

    # Genre match — categorical, full points or zero
    if song["genre"] == user_prefs.get("genre", ""):
        score += 2.0
        reasons.append(f"genre match: {song['genre']} (+2.0)")

    # Mood match — categorical, full points or zero
    if song["mood"] == user_prefs.get("mood", ""):
        score += 1.5
        reasons.append(f"mood match: {song['mood']} (+1.5)")

    # Energy proximity — numeric, scaled to 1.5 pts max
    if "energy" in user_prefs:
        energy_pts = (1.0 - abs(song["energy"] - user_prefs["energy"])) * 1.5
        score += energy_pts
        reasons.append(f"energy {song['energy']} vs target {user_prefs['energy']} (+{energy_pts:.2f})")

    # Acousticness proximity — numeric, scaled to 1.0 pt max
    if "acousticness" in user_prefs:
        acousticness_pts = (1.0 - abs(song["acousticness"] - user_prefs["acousticness"])) * 1.0
        score += acousticness_pts
        reasons.append(f"acousticness {song['acousticness']} vs target {user_prefs['acousticness']} (+{acousticness_pts:.2f})")

    # Speechiness proximity — numeric, scaled to 0.5 pts max
    if "speechiness" in user_prefs:
        speechiness_pts = (1.0 - abs(song["speechiness"] - user_prefs["speechiness"])) * 0.5
        score += speechiness_pts
        reasons.append(f"speechiness {song['speechiness']} vs target {user_prefs['speechiness']} (+{speechiness_pts:.2f})")

    # Instrumentalness proximity — numeric, scaled to 0.5 pts max
    if "instrumentalness" in user_prefs:
        instrumentalness_pts = (1.0 - abs(song["instrumentalness"] - user_prefs["instrumentalness"])) * 0.5
        score += instrumentalness_pts
        reasons.append(f"instrumentalness {song['instrumentalness']} vs target {user_prefs['instrumentalness']} (+{instrumentalness_pts:.2f})")

    return round(score, 3), reasons


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """Score every song in the catalog, sort by score descending, and return the top k as (song, score, explanation) tuples."""
    scored = []
    for song in songs:
        score, reasons = score_song(user_prefs, song)
        explanation = " | ".join(reasons)
        scored.append((song, score, explanation))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:k]
