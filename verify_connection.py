"""Manual script to verify Gemini API connectivity without exposing secrets."""

import sys
from app.llm.gemini_client import generate_text


def verify_connection() -> bool:
    """Perform a lightweight test request to Gemini."""
    try:
        print("Sending connectivity verification request to Gemini...")
        response = generate_text("Respond with exactly: Gemini connection successful")
        print(f"Result: {response.strip()}")
        return True
    except Exception as exc:
        print(f"Verification failed: {type(exc).__name__}: {exc}")
        return False


if __name__ == "__main__":
    success = verify_connection()
    sys.exit(0 if success else 1)
