
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

NOT_FOUND_MESSAGE = "Information not found in uploaded documents."

_client = None


def get_gemini_client():
    """Initialize and reuse the Gemini API client."""

    global _client

    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is not configured.")

        _client = genai.Client(api_key=api_key)

    return _client


def generate_answer(prompt: str) -> str:
    """Generate an answer using Google Gemini."""

    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    client = get_gemini_client()

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=1024,
            ),
        )

        answer = response.text

        if not answer or not answer.strip():
            raise RuntimeError("Gemini returned an empty response.")

        return answer.strip()

    except Exception as exc:
        raise RuntimeError(
            f"Gemini answer generation failed: {exc}"
        ) from exc
