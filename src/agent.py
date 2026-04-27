import os
import json
import anthropic
from dotenv import load_dotenv
from typing import Dict, List, Tuple

load_dotenv()

_client = None

DEFAULT_WEIGHTS = {
    "genre":            2.0,
    "mood":             1.5,
    "energy":           1.5,
    "acousticness":     1.0,
    "speechiness":      0.5,
    "instrumentalness": 0.5,
}


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError("ANTHROPIC_API_KEY not set.")
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


def score_song_weighted(user_prefs: Dict, song: Dict, weights: Dict) -> Tuple[float, List[str]]:
    """Score a song using custom weights instead of the hardcoded defaults."""
    score = 0.0
    reasons = []

    if song["genre"] == user_prefs.get("genre", ""):
        pts = weights.get("genre", 2.0)
        score += pts
        reasons.append(f"genre match: {song['genre']} (+{pts:.2f})")

    if song["mood"] == user_prefs.get("mood", ""):
        pts = weights.get("mood", 1.5)
        score += pts
        reasons.append(f"mood match: {song['mood']} (+{pts:.2f})")

    for feature, default_w in [("energy", 1.5), ("acousticness", 1.0), ("speechiness", 0.5), ("instrumentalness", 0.5)]:
        if feature in user_prefs:
            w = weights.get(feature, default_w)
            pts = (1.0 - abs(song[feature] - user_prefs[feature])) * w
            score += pts
            reasons.append(f"{feature} {song[feature]} vs target {user_prefs[feature]} (+{pts:.2f})")

    return round(score, 3), reasons


def recommend_weighted(user_prefs: Dict, songs: List[Dict], weights: Dict, k: int = 5) -> List[Tuple]:
    """Run scoring with custom weights and return top-k results."""
    scored = []
    for song in songs:
        score, reasons = score_song_weighted(user_prefs, song, weights)
        scored.append((song, score, " | ".join(reasons)))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:k]


def _build_assessment_prompt(user_prefs: Dict, input_tracks: List[Dict],
                              recommendations: List[Tuple], weights: Dict) -> str:
    prefs_text = "\n".join(f"  {k}: {v}" for k, v in user_prefs.items())

    input_text = ""
    for t in input_tracks:
        input_text += f"  - {t['title']} by {t['artist']}"
        for k in ["energy", "acousticness", "speechiness", "instrumentalness"]:
            if k in t:
                input_text += f" | {k}: {t[k]}"
        input_text += "\n"

    recs_text = ""
    for rank, (song, score, _) in enumerate(recommendations, 1):
        recs_text += (
            f"  #{rank} {song['title']} by {song['artist']}"
            f" | energy: {song['energy']} | acousticness: {song['acousticness']}"
            f" | speechiness: {song['speechiness']} | instrumentalness: {song['instrumentalness']}"
            f" | score: {score:.2f}\n"
        )

    weights_text = "\n".join(f"  {k}: {v}" for k, v in weights.items())

    return f"""You are evaluating a music recommendation system. The user provided songs they like, and the system recommended catalog songs using a weighted scoring algorithm.

USER'S INPUT SONGS (what they actually like):
{input_text}
CURRENT SCORING WEIGHTS:
{weights_text}

TOP RECOMMENDATIONS PRODUCED:
{recs_text}
TASK: Compare the audio features of the input songs vs the recommended songs. Identify which features have the biggest mismatch. Then suggest adjusted weights that would better reflect what the user actually likes.

Respond ONLY with a valid JSON object in this exact format (no extra text):
{{
  "analysis": "one sentence describing the main mismatch",
  "weights": {{
    "genre": <number>,
    "mood": <number>,
    "energy": <number>,
    "acousticness": <number>,
    "speechiness": <number>,
    "instrumentalness": <number>
  }}
}}

Keep total weight sum close to 7.0. Adjust individual weights up or down by at most 0.5."""


def run_agentic_loop(user_prefs: Dict, input_tracks: List[Dict],
                     songs: List[Dict], k: int = 5) -> Dict:
    """
    Run two rounds of scoring with Claude self-assessment between them.
    Returns a dict with round1, round2, analysis, old_weights, new_weights.
    """
    client = _get_client()

    # Round 1 — default weights
    round1 = recommend_weighted(user_prefs, songs, DEFAULT_WEIGHTS, k)

    # Claude assesses and suggests new weights
    prompt = _build_assessment_prompt(user_prefs, input_tracks, round1, DEFAULT_WEIGHTS)
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = response.content[0].text.strip()
    raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        parsed = json.loads(raw)
        new_weights = parsed.get("weights", DEFAULT_WEIGHTS)
        analysis = parsed.get("analysis", "No analysis provided.")
    except (json.JSONDecodeError, KeyError):
        new_weights = DEFAULT_WEIGHTS
        analysis = "Claude could not parse weights — using defaults."

    # Round 2 — adjusted weights
    round2 = recommend_weighted(user_prefs, songs, new_weights, k)

    return {
        "round1":       round1,
        "round2":       round2,
        "analysis":     analysis,
        "old_weights":  DEFAULT_WEIGHTS,
        "new_weights":  new_weights,
    }
