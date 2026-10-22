from typing import Dict, List, Tuple

from openai import APIConnectionError, AuthenticationError, RateLimitError

try:
    from src.openai_client import describe_rate_limit, generate_text
except ImportError:
    from openai_client import describe_rate_limit, generate_text


def _build_prompt(user_prefs: Dict, recommendations: List[Tuple]) -> str:
    prefs_text = "\n".join(
        f"  {key}: {value}" for key, value in user_prefs.items()
    )

    song_sections = []
    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        song_sections.append(
            f"#{rank} {song['title']} by {song['artist']}"
            f" | Score: {score:.2f}/7.00"
            f" | Genre: {song['genre']} | Mood: {song['mood']}"
            f"\n    Scoring: {explanation}"
        )

    return f"""A scoring system has already retrieved and ranked the best matching
songs for a listener. Write a short, personalized explanation using only the
songs below.

LISTENER PREFERENCES:
{prefs_text}

RETRIEVED SONGS:
{chr(10).join(song_sections)}

For each song, write one or two natural sentences explaining why it fits. Go
beyond restating the score and refer to mood, energy, or listening context. Do
not recommend songs outside this list."""


def get_related_songs(top_song: Dict, user_prefs: Dict) -> str:
    """Ask OpenAI to suggest real songs similar to the top-ranked match."""
    try:
        genre = user_prefs.get("genre", top_song.get("genre", ""))
        mood = user_prefs.get("mood", top_song.get("mood", ""))

        prompt = f"""The listener's top result is "{top_song['title']}" by
{top_song['artist']} (genre: {top_song['genre']}, mood: {top_song['mood']}).
Their profile prefers genre {genre} and mood {mood}.

Suggest exactly four real songs outside the supplied catalog. Use one line each:
"Song Title" by Artist Name — reason it fits."""

        return generate_text(
            prompt,
            instructions=(
                "You are a careful music discovery assistant. Recommend only real "
                "songs and follow the requested one-song-per-line format."
            ),
            max_output_tokens=400,
        )
    except EnvironmentError as error:
        return f"[Related songs unavailable — {error}]"
    except AuthenticationError:
        return "[Related songs unavailable — invalid API key.]"
    except APIConnectionError:
        return "[Related songs unavailable — no internet connection.]"
    except RateLimitError as error:
        return f"[Related songs unavailable — {describe_rate_limit(error)}]"
    except Exception as error:
        return f"[Related songs unavailable — {error}]"


def get_rag_explanation(
    user_prefs: Dict, recommendations: List[Tuple]
) -> str:
    """Send retrieved songs to OpenAI and return a personalized explanation."""
    try:
        return generate_text(
            _build_prompt(user_prefs, recommendations),
            instructions=(
                "You explain results selected by a deterministic music recommender. "
                "Never replace or add to the supplied ranked songs."
            ),
            max_output_tokens=512,
        )
    except EnvironmentError as error:
        return f"[RAG unavailable — {error}]"
    except AuthenticationError:
        return "[RAG unavailable — invalid API key. Check your .env file.]"
    except APIConnectionError:
        return "[RAG unavailable — no internet connection.]"
    except RateLimitError as error:
        return f"[RAG unavailable — {describe_rate_limit(error)}]"
    except Exception as error:
        return f"[RAG unavailable — {error}]"
