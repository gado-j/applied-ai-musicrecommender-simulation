"""Discover songs from user-provided seeds, then verify them on Spotify."""

import re
from typing import Callable, Dict, List, Optional

from pydantic import BaseModel

try:
    from src.genre_space import BY_NAME, adventurous_genres, nearby_genres
    from src.openai_client import generate_structured
    from src.spotify import find_spotify_track
except ImportError:
    from genre_space import BY_NAME, adventurous_genres, nearby_genres
    from openai_client import generate_structured
    from spotify import find_spotify_track


class SuggestedSong(BaseModel):
    title: str
    artist: str
    reason: str


class DiscoveryPlan(BaseModel):
    vibe: str
    description: str
    songs: List[SuggestedSong]


class VibeProfile(BaseModel):
    summary: str
    microgenres: List[str]
    energy: int
    electronic: int


MODES = {
    "Stay close": "Stay faithful to the seeds and selected microgenres. Favor a very similar mood and sound.",
    "Explore nearby": "Use the selected microgenres plus neighboring styles. Keep a recognizable thread to the seeds.",
    "Surprise me": "Make tasteful, wider genre connections. Keep one emotional or rhythmic link to the seeds, but avoid obvious same-style picks.",
}


def _song_key(title: str, artist: str) -> str:
    text = f"{title} {artist}".casefold()
    return re.sub(r"[^a-z0-9]+", "", text)


def _seed_lines(seeds):
    # Spotify's catalog metadata is not used as model input.
    return [
        f"- {seed.get('input_title', seed['title'])} by "
        f"{seed.get('input_artist', seed['artist'])}"
        for seed in seeds
    ]


def infer_vibe(seeds, target_vibe=""):
    """Build an editable hypothesis from listener-entered song names."""
    if not seeds:
        raise ValueError("Add at least one song before profiling the vibe.")
    result = generate_structured(
        "Listener-entered songs:\n" + "\n".join(_seed_lines(seeds))
        + "\nListener's desired direction: " + (target_vibe.strip() or "infer from songs")
        + "\nChoose 2–4 microgenres from this exact list: " + ", ".join(BY_NAME)
        + "\nReturn a short, vivid one-sentence summary and two 0–100 estimates: "
        "energy (calm to intense) and electronic (organic to synthetic). "
        "These are subjective taste coordinates, not measured song features.",
        VibeProfile,
        instructions="You are a thoughtful music curator. Treat the listener's song names as clues, not measured audio data. Pick only supplied microgenres.",
    )
    genres = [name for name in result.microgenres if name in BY_NAME]
    return {
        "summary": result.summary.strip()[:240],
        "microgenres": list(dict.fromkeys(genres))[:4],
        "energy": max(0, min(100, result.energy)),
        "electronic": max(0, min(100, result.electronic)),
    }


def discover_from_profile(seeds, profile, mode="Explore nearby", feedback=None,
                          previous=None, *, trail_choice=None, limit=8, lookup=None):
    """Suggest and verify a fresh batch using the editable vibe and feedback."""
    if not seeds:
        raise ValueError("Add at least one song before finding matches.")
    if mode not in MODES:
        raise ValueError("Unknown discovery mode.")
    if trail_choice and (trail_choice.get("start") not in BY_NAME
                         or trail_choice.get("genre") not in BY_NAME):
        raise ValueError("Unknown listening trail genre.")
    lookup = lookup or find_spotify_track
    genres = [name for name in profile.get("microgenres", []) if name in BY_NAME]
    if trail_choice:
        # The route's destination is the primary discovery direction. Use its
        # neighbors as bridges instead of falling back to the seed profile.
        neighbors = nearby_genres([trail_choice["genre"]]) if mode != "Stay close" else []
    else:
        neighbors = (nearby_genres(genres) if mode == "Explore nearby"
                     else adventurous_genres(genres) if mode == "Surprise me" else [])
    feedback = feedback or []
    previous = previous or []
    liked = [f"{item['suggested_title']} by {item['suggested_artist']}"
             for item in feedback if item.get("rating") == "like"][:12]
    disliked = [f"{item['suggested_title']} by {item['suggested_artist']}"
                for item in feedback if item.get("rating") == "dislike"][:12]
    excluded = [f"{item['suggested_title']} by {item['suggested_artist']}"
                for item in previous if item.get("suggested_title") and item.get("suggested_artist")][:24]
    trail_direction = ""
    if trail_choice:
        trail_direction = (
            "\nChosen listening trail: start at " + trail_choice["start"]
            + "; travel toward " + trail_choice["genre"]
            + ". Treat the destination as the primary direction even if the "
            "editable profile suggests another style. Recommend songs that fit "
            "or bridge toward it while preserving a musical link to the "
            "listener's songs. The trail is an "
            "editorial taste cue, not a measured Spotify genre classification."
        )
    prompt = (
        "Listener-entered songs:\n" + "\n".join(_seed_lines(seeds))
        + "\nEditable vibe: " + str(profile.get("summary", ""))[:240]
        + "\nSelected microgenres: " + (", ".join(genres) or "not specified")
        + "\nNearby or bridging genres: " + (", ".join(neighbors) or "none")
        + f"\nEnergy preference (0–100): {max(0, min(100, int(profile.get('energy', 50))))}"
        + f"\nElectronic preference (0–100): {max(0, min(100, int(profile.get('electronic', 50))))}"
        + "\nDiscovery mode: " + mode + ". " + MODES[mode]
        + trail_direction
        + "\nLiked prior suggestions: " + ("; ".join(liked) or "none")
        + "\nDisliked prior suggestions (avoid these and their traits): " + ("; ".join(disliked) or "none")
        + "\nAlready shown (do not repeat): " + ("; ".join(excluded) or "none")
        + "\nSuggest 16 real, distinct songs by varied artists, outside the listener's exact songs. "
        "Include a specific, concise reason for each, based on the vibe or discovery jump."
    )
    plan = generate_structured(
        prompt, DiscoveryPlan,
        instructions="You are a music discovery curator. Recommend only real songs you know; do not invent titles. Respect the discovery mode and feedback. Output concise copy.",
    )
    result = _verify_plan(plan, seeds, lookup, limit=limit,
                          blocked_names={_song_key(item["suggested_title"], item["suggested_artist"])
                                         for item in previous if item.get("suggested_title") and item.get("suggested_artist")}
                          | {_song_key(item["suggested_title"], item["suggested_artist"])
                             for item in feedback if item.get("rating") == "dislike"})
    result["mode"] = mode
    result["bridges"] = neighbors
    result["trail_start"] = trail_choice["start"] if trail_choice else ""
    result["trail_genre"] = trail_choice["genre"] if trail_choice else ""
    return result


def _verify_plan(plan, seeds, lookup, *, limit=8, blocked_names=None):
    seen_ids = {seed.get("id") for seed in seeds if seed.get("id")}
    seen_names = set(blocked_names or ())
    seen_names.update(
        key for seed in seeds for key in (
            _song_key(seed["title"], seed["artist"]),
            _song_key(seed.get("input_title", seed["title"]),
                      seed.get("input_artist", seed["artist"])),
        )
    )
    verified = []
    for suggestion in plan.songs[:16]:
        if not suggestion.title.strip() or not suggestion.artist.strip():
            continue
        suggested_key = _song_key(suggestion.title, suggestion.artist)
        if suggested_key in seen_names:
            continue
        seen_names.add(suggested_key)
        track = lookup(suggestion.title, suggestion.artist)
        if not track or track.get("id") in seen_ids:
            continue
        verified_key = _song_key(track["title"], track["artist"])
        if verified_key in seen_names and verified_key != suggested_key:
            continue
        seen_ids.add(track["id"])
        seen_names.add(verified_key)
        verified.append({
            **track,
            "suggested_title": suggestion.title.strip(),
            "suggested_artist": suggestion.artist.strip(),
            "reason": suggestion.reason.strip(),
            "spotify_url": track.get("spotify_url")
            or f"https://open.spotify.com/track/{track['id']}",
        })
        if len(verified) >= limit:
            break
    return {"vibe": plan.vibe.strip(), "description": plan.description.strip(),
            "recommendations": verified}


def discover_songs(
    seeds: List[Dict],
    target_vibe: str = "",
    *,
    limit: int = 8,
    lookup: Optional[Callable[[str, str], Optional[Dict]]] = None,
) -> Dict:
    """Infer a vibe from the user's titles and verify suggested songs."""
    if not seeds:
        raise ValueError("Add at least one song before finding matches.")
    lookup = lookup or find_spotify_track

    # Only user-entered text goes to the model; Spotify data is used for verification.
    seed_lines = _seed_lines(seeds)
    prompt = (
        "The listener chose these songs:\n"
        + "\n".join(seed_lines)
        + "\n\nWhat they want more of: "
        + (target_vibe.strip() or "the shared vibe of these songs")
        + "\n\nDescribe the musical vibe in one short sentence. Suggest 12 real, "
        "distinct songs that fit it. Exclude the listener's exact songs. "
        "Include a brief, specific reason for each choice. Vary the artists."
    )
    plan = generate_structured(
        prompt,
        DiscoveryPlan,
        instructions=(
            "You are a music discovery assistant. Infer the listener's desired "
            "vibe from their own song titles and optional direction. Suggest "
            "real songs and artists you know, without inventing titles."
        ),
    )

    return _verify_plan(plan, seeds, lookup, limit=limit)
