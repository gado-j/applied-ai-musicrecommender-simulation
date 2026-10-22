from typing import Dict, List, Tuple

from pydantic import BaseModel, Field

try:
    from src.openai_client import generate_structured
except ImportError:
    from openai_client import generate_structured

DEFAULT_WEIGHTS = {
    "genre": 2.0,
    "mood": 1.5,
    "energy": 1.5,
    "acousticness": 1.0,
    "speechiness": 0.5,
    "instrumentalness": 0.5,
}


class AdjustedWeights(BaseModel):
    genre: float = Field(ge=1.5, le=2.5)
    mood: float = Field(ge=1.0, le=2.0)
    energy: float = Field(ge=1.0, le=2.0)
    acousticness: float = Field(ge=0.5, le=1.5)
    speechiness: float = Field(ge=0.0, le=1.0)
    instrumentalness: float = Field(ge=0.0, le=1.0)


class WeightAssessment(BaseModel):
    analysis: str
    weights: AdjustedWeights


def score_song_weighted(
    user_prefs: Dict, song: Dict, weights: Dict
) -> Tuple[float, List[str]]:
    """Score a song using custom weights instead of the hardcoded defaults."""
    score = 0.0
    reasons = []

    if song["genre"] == user_prefs.get("genre", ""):
        points = weights.get("genre", 2.0)
        score += points
        reasons.append(f"genre match: {song['genre']} (+{points:.2f})")

    if song["mood"] == user_prefs.get("mood", ""):
        points = weights.get("mood", 1.5)
        score += points
        reasons.append(f"mood match: {song['mood']} (+{points:.2f})")

    numeric_features = [
        ("energy", 1.5),
        ("acousticness", 1.0),
        ("speechiness", 0.5),
        ("instrumentalness", 0.5),
    ]
    for feature, default_weight in numeric_features:
        if feature in user_prefs:
            weight = weights.get(feature, default_weight)
            points = (1.0 - abs(song[feature] - user_prefs[feature])) * weight
            score += points
            reasons.append(
                f"{feature} {song[feature]} vs target "
                f"{user_prefs[feature]} (+{points:.2f})"
            )

    return round(score, 3), reasons


def recommend_weighted(
    user_prefs: Dict, songs: List[Dict], weights: Dict, k: int = 5
) -> List[Tuple]:
    """Run scoring with custom weights and return top-k results."""
    scored = []
    for song in songs:
        score, reasons = score_song_weighted(user_prefs, song, weights)
        scored.append((song, score, " | ".join(reasons)))
    scored.sort(key=lambda item: item[1], reverse=True)
    return scored[:k]


def _build_assessment_prompt(
    user_prefs: Dict,
    input_tracks: List[Dict],
    recommendations: List[Tuple],
    weights: Dict,
) -> str:
    prefs_text = "\n".join(f"  {key}: {value}" for key, value in user_prefs.items())

    input_lines = []
    for track in input_tracks:
        details = [f"{track['title']} by {track['artist']}"]
        for key in [
            "energy",
            "acousticness",
            "speechiness",
            "instrumentalness",
        ]:
            if key in track:
                details.append(f"{key}: {track[key]}")
        input_lines.append("  - " + " | ".join(details))

    recommendation_lines = []
    for rank, (song, score, _) in enumerate(recommendations, 1):
        recommendation_lines.append(
            f"  #{rank} {song['title']} by {song['artist']}"
            f" | energy: {song['energy']}"
            f" | acousticness: {song['acousticness']}"
            f" | speechiness: {song['speechiness']}"
            f" | instrumentalness: {song['instrumentalness']}"
            f" | score: {score:.2f}"
        )

    weights_text = "\n".join(f"  {key}: {value}" for key, value in weights.items())

    return f"""Evaluate a music recommendation system. The user supplied songs they
like, and a deterministic weighted scorer produced catalog recommendations.

USER'S INPUT SONGS:
{chr(10).join(input_lines)}

USER TASTE PROFILE:
{prefs_text}

CURRENT SCORING WEIGHTS:
{weights_text}

TOP RECOMMENDATIONS:
{chr(10).join(recommendation_lines)}

Compare the input songs with the recommendations. Identify the largest feature
mismatch and propose adjusted weights. Keep the total at 7.0 and change each
individual weight by no more than 0.5."""


def _normalize_weights(weights: Dict[str, float]) -> Dict[str, float]:
    """Normalize proposed weights to preserve the seven-point score scale."""
    total = sum(weights.values())
    if total <= 0:
        return DEFAULT_WEIGHTS.copy()
    return {
        key: round(value * 7.0 / total, 4)
        for key, value in weights.items()
    }


def run_agentic_loop(
    user_prefs: Dict,
    input_tracks: List[Dict],
    songs: List[Dict],
    k: int = 5,
) -> Dict:
    """Run two scoring rounds with OpenAI self-assessment between them."""
    round1 = recommend_weighted(user_prefs, songs, DEFAULT_WEIGHTS, k)

    prompt = _build_assessment_prompt(
        user_prefs, input_tracks, round1, DEFAULT_WEIGHTS
    )
    assessment = generate_structured(
        prompt,
        WeightAssessment,
        instructions=(
            "You evaluate a deterministic music recommender. Compare the user's "
            "input tracks with its results and return safe weight adjustments."
        ),
    )
    new_weights = _normalize_weights(assessment.weights.model_dump())
    round2 = recommend_weighted(user_prefs, songs, new_weights, k)

    return {
        "round1": round1,
        "round2": round2,
        "analysis": assessment.analysis,
        "old_weights": DEFAULT_WEIGHTS,
        "new_weights": new_weights,
    }
