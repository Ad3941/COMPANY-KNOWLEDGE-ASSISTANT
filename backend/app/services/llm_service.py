
import os

from dotenv import load_dotenv
from groq import Groq


load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"
NOT_FOUND_MESSAGE = "Information not found in uploaded documents."

_client = None


def get_groq_client():
    """Initialize and reuse the Groq API client."""

    global _client

    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY is not configured.")

        _client = Groq(
            api_key=api_key,
            timeout=30.0,
            max_retries=1,
        )

    return _client


def generate_answer(prompt: str) -> str:
    """Generate an answer using the Groq LLM."""

    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    client = get_groq_client()

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        temperature=0.1,
        max_completion_tokens=1024,
    )

    answer = response.choices[0].message.content

    if not answer or not answer.strip():
        raise RuntimeError("Groq returned an empty response.")

    return answer.strip()
