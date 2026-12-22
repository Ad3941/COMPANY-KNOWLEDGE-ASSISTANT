
from app.services.prompt_builder import NOT_FOUND_MESSAGE


CLARIFICATION_PHRASES = (
    "could you clarify",
    "please clarify",
    "which product",
    "which plan",
    "which type",
    "which role",
    "what do you mean",
    "please specify",
    "can you specify",
    "could you specify",
    "provide more details",
    "need more information",
)


def evaluate_abstention(
    expected_behavior: str,
    generated_answer: str,
) -> dict:

    answer = (generated_answer or "").strip()
    normalized = answer.lower()

    if expected_behavior not in {"answer", "abstain", "clarify"}:
        raise ValueError("Invalid expected_behavior.")

    if expected_behavior == "abstain":
        passed = (
            normalized == NOT_FOUND_MESSAGE.lower()
        )

        return {
            "expected_behavior": expected_behavior,
            "passed": passed,
            "explanation": (
                "Correct abstention message returned."
                if passed
                else "Expected the exact configured abstention message."
            ),
        }

    if expected_behavior == "clarify":
        asks_for_clarification = (
            "?" in answer
            and any(
                phrase in normalized
                for phrase in CLARIFICATION_PHRASES
            )
        )

        return {
            "expected_behavior": expected_behavior,
            "passed": asks_for_clarification,
            "explanation": (
                "The answer requests clarification."
                if asks_for_clarification
                else "The answer does not clearly request the missing information."
            ),
        }

    is_abstention = normalized == NOT_FOUND_MESSAGE.lower()

    return {
        "expected_behavior": expected_behavior,
        "passed": bool(answer) and not is_abstention,
        "explanation": (
            "An answer was generated."
            if answer and not is_abstention
            else "Expected an answer, but the system abstained or returned empty text."
        ),
    }
