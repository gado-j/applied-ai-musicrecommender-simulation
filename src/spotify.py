import os
import json
import spotipy
import anthropic
from spotipy.oauth2 import SpotifyClientCredentials
from dotenv import load_dotenv
from typing import Dict, List, Optional

load_dotenv()

_spotify_client = None
_anthropic_client = None


def _get_spotify() -> spotipy.Spotify:
    global _spotify_client
    if _spotify_client is None:
        client_id = os.getenv("SPOTIFY_CLIENT_ID")
        client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")
        if not client_id or not client_secret:
            raise EnvironmentError("SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET must be set in .env")
        auth = SpotifyClientCredentials(client_id=client_id, client_secret=client_secret)
        _spotify_client = spotipy.Spotify(auth_manager=auth)
    return _spotify_client


def _get_anthropic() -> anthropic.Anthropic:
    global _anthropic_client
    if _anthropic_client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError("ANTHROPIC_API_KEY not set.")
        _anthropic_client = anthropic.Anthropic(api_key=api_key)
    return _anthropic_client


CATALOG_GENRES = [
    "R&B", "classical", "country", "electronic", "folk", "folk pop",
    "funk", "hip-hop", "indie", "indie pop", "jazz", "lofi",
    "metal", "rock", "synthpop", "synthwave", "trip-hop",
]

CATALOG_MOODS = [
    "chill", "dreamy", "energetic", "happy", "intense",
    "melancholy", "moody", "romantic", "uplifting",
]


def _estimate_features(title: str, artist: str, spotify_genre: str) -> Dict:
    """Ask Claude to estimate audio features, genre, and mood for a song."""
    client = _get_anthropic()
    genres_list = ", ".join(CATALOG_GENRES)
    moods_list = ", ".join(CATALOG_MOODS)

    prompt = f"""Estimate the audio features and classify the genre/mood for this song based on your knowledge:

Song: "{title}" by {artist} (Spotify genre hint: {spotify_genre})

Choose genre from ONLY this list: {genres_list}
Choose mood from ONLY this list: {moods_list}

Respond ONLY with a valid JSON object, no extra text:
{{
  "energy": <0.0 to 1.0>,
  "acousticness": <0.0 to 1.0>,
  "speechiness": <0.0 to 1.0>,
  "instrumentalness": <0.0 to 1.0>,
  "valence": <0.0 to 1.0>,
  "danceability": <0.0 to 1.0>,
  "genre": "<one genre from the list above>",
  "mood": "<one mood from the list above>"
}}"""

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = response.content[0].text.strip()
    raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "energy": 0.5, "acousticness": 0.5, "speechiness": 0.05,
            "instrumentalness": 0.1, "valence": 0.5, "danceability": 0.5,
            "genre": "rock", "mood": "energetic",
        }


def search_track(title: str, artist: str) -> Optional[Dict]:
    """Search Spotify to verify the track exists, then use Claude to estimate audio features."""
    client = _get_spotify()

    query = f"track:{title} artist:{artist}"
    results = client.search(q=query, type="track", limit=1)
    items = results["tracks"]["items"]

    if not items:
        return None

    track = items[0]
    track_name = track["name"]
    track_artist = track["artists"][0]["name"]
    genre = track["artists"][0].get("genres", ["unknown"])[0] if track["artists"] else "unknown"

    features = _estimate_features(track_name, track_artist, genre)

    return {
        "id":               f"user_{track_id}" if (track_id := track["id"]) else "user_unknown",
        "title":            track_name,
        "artist":           track_artist,
        "genre":            features.get("genre", "rock"),
        "mood":             features.get("mood", "energetic"),
        "energy":           round(features.get("energy", 0.5), 3),
        "acousticness":     round(features.get("acousticness", 0.5), 3),
        "speechiness":      round(features.get("speechiness", 0.05), 3),
        "instrumentalness": round(features.get("instrumentalness", 0.1), 3),
        "valence":          round(features.get("valence", 0.5), 3),
        "danceability":     round(features.get("danceability", 0.5), 3),
        "tempo_bpm":        120,
    }


def build_profile_from_tracks(tracks: List[Dict]) -> Dict:
    """Average the numeric features of multiple tracks into a single user profile."""
    if not tracks:
        return {}

    numeric_keys = ["energy", "acousticness", "speechiness", "instrumentalness", "valence", "danceability"]
    profile = {}

    for key in numeric_keys:
        values = [t[key] for t in tracks if key in t]
        if values:
            profile[key] = round(sum(values) / len(values), 3)

    return profile
