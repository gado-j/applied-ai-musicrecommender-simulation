"""Shared OpenAI Responses API client helpers for VibeMatch."""

import os
from typing import Type, TypeVar

from dotenv import load_dotenv
from openai import OpenAI, RateLimitError
from pydantic import BaseModel

load_dotenv()

DEFAULT_MODEL = "gpt-5.6-sol"
T = TypeVar("T", bound=BaseModel)

_client = None


def describe_rate_limit(error: RateLimitError) -> str:
    """Return an actionable message without exposing the raw API response."""
    body = getattr(error, "body", None)
    code = body.get("code") if isinstance(body, dict) else None
    if code in {"credit_balance_exhausted", "insufficient_quota"}:
        return (
            "Your OpenAI API project has no credits remaining. Add credits in "
            "[OpenAI API billing](https://platform.openai.com/settings/organization/billing/) "
            "and try again."
        )
    return "OpenAI is rate limiting requests. Wait a moment and try again."


def get_model() -> str:
    """Return the configured OpenAI model, or VibeMatch's default model."""
    return os.getenv("OPENAI_MODEL", DEFAULT_MODEL)


def get_client() -> OpenAI:
    """Create the OpenAI client lazily so pure scoring remains API-key free."""
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "OPENAI_API_KEY not set. Add it to your .env file."
            )
        _client = OpenAI(api_key=api_key)
    return _client


def generate_text(
    prompt: str,
    *,
    instructions: str,
    max_output_tokens: int = 512,
) -> str:
    """Generate plain text through the OpenAI Responses API."""
    response = get_client().responses.create(
        model=get_model(),
        instructions=instructions,
        input=prompt,
        reasoning={"effort": "low"},
        max_output_tokens=max_output_tokens,
    )
    return response.output_text.strip()


def generate_structured(
    prompt: str,
    schema: Type[T],
    *,
    instructions: str,
) -> T:
    """Generate and validate a Pydantic object using Structured Outputs."""
    response = get_client().responses.parse(
        model=get_model(),
        instructions=instructions,
        input=prompt,
        reasoning={"effort": "low"},
        text_format=schema,
    )
    if response.output_parsed is None:
        raise ValueError("OpenAI returned no structured output.")
    return response.output_parsed
