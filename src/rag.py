import os
import anthropic
from dotenv import load_dotenv
from typing import Dict, List, Tuple

load_dotenv()

_client = None

def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError("ANTHROPIC_API_KEY not set. Add it to your .env file.")
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


def _build_prompt(user_prefs: Dict, recommendations: List[Tuple]) -> str:
    prefs_text = "\n".join(f"  {k}: {v}" for k, v in user_prefs.items())

    songs_text = ""
    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        songs_text += (
            f"\n#{rank} {song['title']} by {song['artist']}"
            f" | Score: {score:.2f}/7.00"
            f" | Genre: {song['genre']} | Mood: {song['mood']}"
            f"\n    Scoring: {explanation}\n"
        )

    return f"""You are a music recommendation assistant. A scoring system has already retrieved and ranked the best-matching songs for a listener. Your job is to write a short, personalized recommendation using only the songs listed below.

LISTENER PREFERENCES:
{prefs_text}

RETRIEVED SONGS (ranked by match score):
{songs_text}
For each song, write 1-2 natural sentences explaining why it fits this listener — go beyond restating the score. Speak to the mood, energy, or listening context. Keep the tone conversational and warm. Do not recommend songs outside this list."""


def get_related_songs(top_song: Dict, user_prefs: Dict) -> str:
    """Ask Claude to suggest real songs similar to the top-ranked match."""
    try:
        client = _get_client()
        genre = user_prefs.get("genre", top_song.get("genre", ""))
        mood = user_prefs.get("mood", top_song.get("mood", ""))

        prompt = f"""A listener's top recommended song is "{top_song['title']}" by {top_song['artist']} (genre: {top_song['genre']}, mood: {top_song['mood']}).

Their taste profile: genre preference = {genre}, mood preference = {mood}.

Suggest exactly 4 real songs they would enjoy based on this match. For each song write one sentence explaining why it fits.

Format your response exactly like this, one song per line:
"Song Title" by Artist Name — reason it fits."""

        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text
    except EnvironmentError as e:
        return f"[Related songs unavailable — {e}]"
    except anthropic.AuthenticationError:
        return "[Related songs unavailable — invalid API key.]"
    except anthropic.APIConnectionError:
        return "[Related songs unavailable — no internet connection.]"
    except Exception as e:
        return f"[Related songs unavailable — {e}]"


def get_rag_explanation(user_prefs: Dict, recommendations: List[Tuple]) -> str:
    """Send retrieved songs to Claude and return a personalized explanation."""
    try:
        client = _get_client()
        prompt = _build_prompt(user_prefs, recommendations)

        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}],
        )

        return response.content[0].text

    except EnvironmentError as e:
        return f"[RAG unavailable — {e}]"
    except anthropic.AuthenticationError:
        return "[RAG unavailable — invalid API key. Check your .env file.]"
    except anthropic.APIConnectionError:
        return "[RAG unavailable — no internet connection.]"
    except Exception as e:
        return f"[RAG unavailable — {e}]"
