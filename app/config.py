"""Application configuration module."""

import os
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"


def get_gemini_api_key() -> str:
    """Retrieve the Gemini API key from environment variables.

    Returns:
        The configured Gemini API key.

    Raises:
        ValueError: If GEMINI_API_KEY is not set or is empty.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY environment variable is missing or empty. "
            "Please configure GEMINI_API_KEY in your .env file."
        )
    return api_key


def get_gemini_model() -> str:
    """Retrieve the configured Gemini model name.

    Returns:
        The configured model name or the default model.
    """
    return os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_GEMINI_MODEL
