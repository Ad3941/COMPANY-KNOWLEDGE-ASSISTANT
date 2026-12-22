
import json
import re
from typing import Any

from google.genai import types

from app.services.llm_service import get_gemini_client, MODEL_NAME
from evaluation.judges.prompts import build_judge_prompt


REQUIRED_FIELDS = {
    "correctness",
    "relevance",
    "faithfulness",
    "hallucination",
    "pass",
    "explanation",
    "unsupported_claims",
}


def _extract_json(response_text: str) -> dict[str, Any]:
    text = response_text.strip()

    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)

        if not match:
            raise ValueError("Judge did not return valid JSON.")

        result = json.loads(match.group(0))

    if not isinstance(result, dict):
        raise ValueError("Judge response must be a JSON object.")

    missing_fields = REQUIRED_FIELDS - result.keys()

    if missing_fields:
        raise ValueError(
            f"Judge response is missing fields: {sorted(missing_fields)}"
        )

    for field in (
        "correctness",
        "relevance",
        "faithfulness",
        "hallucination",
    ):
        value = result[field]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"Judge score '{field}' must be numeric.")

        if not 0.0 <= value <= 1.0:
            raise ValueError(
                f"Judge score '{field}' must be between 0 and 1."
            )

        result[field] = round(float(value), 4)

    if not isinstance(result["pass"], bool):
        raise ValueError("Judge pass field must be boolean.")

    if not isinstance(result["explanation"], str):
        raise ValueError("Judge explanation must be a string.")

    if not isinstance(result["unsupported_claims"], list):
        raise ValueError("unsupported_claims must be a list.")

    return result


def evaluate_answer_with_judge(
    question: str,
    expected_answer: str,
    expected_behavior: str,
    expected_evidence: list[dict],
    retrieved_context: list[dict],
    generated_answer: str,
) -> dict[str, Any]:

    prompt = build_judge_prompt(
        question=question,
        expected_answer=expected_answer,
        expected_behavior=expected_behavior,
        expected_evidence=expected_evidence,
        retrieved_context=retrieved_context,
        generated_answer=generated_answer,
    )

    client = get_gemini_client()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.0,
            max_output_tokens=1024,
            response_mime_type="application/json",
        ),
    )

    response_text = response.text

    if not response_text or not response_text.strip():
        raise RuntimeError("Gemini judge returned an empty response.")

    return _extract_json(response_text)
