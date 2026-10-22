import os
import re
from difflib import SequenceMatcher
from typing import Dict, List, Optional

import spotipy
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from spotipy.oauth2 import SpotifyClientCredentials

try:
    from src.openai_client import generate_structured
except ImportError:
    from openai_client import generate_structured

load_dotenv()

_spotify_client = None


def _normalized_name(value: str) -> str:
    """Ignore punctuation and common release suffixes when checking a match."""
    value = re.split(r"\s[-–]\s(?:remaster(?:ed)?|live|radio edit)\b", value, 1, flags=re.I)[0]
    value = re.sub(r"\((?:remaster(?:ed)?|live|radio edit)[^)]*\)", "", value, flags=re.I)
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()


def _name_match(requested: str, found: str) -> float:
    left, right = _normalized_name(requested), _normalized_name(found)
    if not left or not right:
        return 0.0
    if left == right:
        return 1.0
    return SequenceMatcher(None, left, right).ratio()


def _get_spotify() -> spotipy.Spotify:
    global _spotify_client
    if _spotify_client is None:
        client_id = os.getenv("SPOTIFY_CLIENT_ID")
        client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")
        if not client_id or not client_secret:
            raise EnvironmentError(
                "SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET must be set in .env"
            )
        auth = SpotifyClientCredentials(
            client_id=client_id, client_secret=client_secret
        )
        _spotify_client = spotipy.Spotify(auth_manager=auth)
    return _spotify_client


def find_spotify_track(title: str, artist: str) -> Optional[Dict]:
    """Find and verify a track without calling OpenAI or estimating features."""
    results = _get_spotify().search(
        q=f"track:{title.strip()} artist:{artist.strip()}", type="track", limit=5
    )
    matches = []
    for track in results.get("tracks", {}).get("items", []):
        title_score = _name_match(title, track.get("name", ""))
        artist_score = max(
            (_name_match(artist, item.get("name", "")) for item in track.get("artists", [])),
            default=0.0,
        )
        if title_score >= 0.75 and artist_score >= 0.75:
            matches.append((title_score + artist_score, track))

    if not matches:
        return None
    track = max(matches, key=lambda item: item[0])[1]
    return {
        "id": track["id"],
        "title": track["name"],
        "artist": track["artists"][0]["name"],
        "spotify_url": track.get("external_urls", {}).get("spotify", ""),
    }


CATALOG_GENRES = [
    "R&B",
    "classical",
    "country",
    "electronic",
    "folk",
    "folk pop",
    "funk",
    "hip-hop",
    "indie",
    "indie pop",
    "jazz",
    "lofi",
    "metal",
    "rock",
    "synthpop",
    "synthwave",
    "trip-hop",
]

CATALOG_MOODS = [
    "chill",
    "dreamy",
    "energetic",
    "happy",
    "intense",
    "melancholy",
    "moody",
    "romantic",
    "uplifting",
]


class TrackFeatures(BaseModel):
    energy: float = Field(ge=0.0, le=1.0)
    acousticness: float = Field(ge=0.0, le=1.0)
    speechiness: float = Field(ge=0.0, le=1.0)
    instrumentalness: float = Field(ge=0.0, le=1.0)
    valence: float = Field(ge=0.0, le=1.0)
    danceability: float = Field(ge=0.0, le=1.0)
    genre: str
    mood: str


def _estimate_features(title: str, artist: str, spotify_genre: str) -> Dict:
    """Ask OpenAI to estimate audio features, genre, and mood for a song."""
    genres_list = ", ".join(CATALOG_GENRES)
    moods_list = ", ".join(CATALOG_MOODS)

    prompt = f"""Estimate normalized audio features for this song:

Song: "{title}" by {artist}
Spotify genre hint: {spotify_genre}

Choose genre only from: {genres_list}
Choose mood only from: {moods_list}"""

    estimate = generate_structured(
        prompt,
        TrackFeatures,
        instructions=(
            "You estimate music metadata conservatively from known information. "
            "Use only the genre and mood options supplied by the user."
        ),
    )
    result = estimate.model_dump()
    if result["genre"] not in CATALOG_GENRES:
        result["genre"] = "rock"
    if result["mood"] not in CATALOG_MOODS:
        result["mood"] = "energetic"
    return result


def search_track(title: str, artist: str) -> Optional[Dict]:
    """Verify a Spotify track, then use OpenAI to estimate its audio features."""
    client = _get_spotify()

    query = f"track:{title} artist:{artist}"
    results = client.search(q=query, type="track", limit=1)
    items = results["tracks"]["items"]

    if not items:
        return None

    track = items[0]
    track_name = track["name"]
    track_artist = track["artists"][0]["name"]
    genres = track["artists"][0].get("genres", [])
    genre_hint = genres[0] if genres else "unknown"
    features = _estimate_features(track_name, track_artist, genre_hint)

    track_id = track.get("id")
    return {
        "id": f"user_{track_id}" if track_id else "user_unknown",
        "title": track_name,
        "artist": track_artist,
        "genre": features["genre"],
        "mood": features["mood"],
        "energy": round(features["energy"], 3),
        "acousticness": round(features["acousticness"], 3),
        "speechiness": round(features["speechiness"], 3),
        "instrumentalness": round(features["instrumentalness"], 3),
        "valence": round(features["valence"], 3),
        "danceability": round(features["danceability"], 3),
        "tempo_bpm": 120,
    }


def build_profile_from_tracks(tracks: List[Dict]) -> Dict:
    """Average numeric features from multiple tracks into a taste profile."""
    if not tracks:
        return {}

    numeric_keys = [
        "energy",
        "acousticness",
        "speechiness",
        "instrumentalness",
        "valence",
        "danceability",
    ]
    profile = {}
    for key in numeric_keys:
        values = [track[key] for track in tracks if key in track]
        if values:
            profile[key] = round(sum(values) / len(values), 3)
    return profile
