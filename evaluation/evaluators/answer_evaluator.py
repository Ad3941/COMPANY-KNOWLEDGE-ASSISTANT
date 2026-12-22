
from evaluation.judges.judge import evaluate_answer_with_judge

from evaluation.evaluators.abstention_evaluator import (
    evaluate_abstention,
)

from evaluation.evaluators.citation_evaluator import (
    evaluate_citations,
)

from evaluation.evaluators.hallucination_evaluator import (
    evaluate_hallucinations,
)


def evaluate_answer(
    case: dict,
    generated_answer: str,
    retrieved_chunks: list[dict],
) -> dict:

    abstention_result = evaluate_abstention(
        expected_behavior=case["expected_behavior"],
        generated_answer=generated_answer,
    )

    citation_result = evaluate_citations(
        generated_answer=generated_answer,
        retrieved_chunks=retrieved_chunks,
    )

    judge_result = None
    judge_error = None

    try:
        judge_result = evaluate_answer_with_judge(
            question=case["question"],
            expected_answer=case["reference_answer"],
            expected_behavior=case["expected_behavior"],
            expected_evidence=case["evidence"],
            retrieved_context=retrieved_chunks,
            generated_answer=generated_answer,
        )

    except Exception as exc:
        judge_error = str(exc)

    hallucination_result = evaluate_hallucinations(
        expected_evidence=case["evidence"],
        retrieved_chunks=retrieved_chunks,
        judge_result=judge_result,
    )

    judge_passed = (
        judge_result is not None
        and judge_result["pass"]
    )

    overall_passed = (
        judge_passed
        and abstention_result["passed"]
        and citation_result["passed"]
        and not hallucination_result["hallucination_detected"]
    )

    return {
        "id": case["id"],
        "expected_behavior": case["expected_behavior"],
        "generated_answer": generated_answer,
        "judge_status": (
            "success" if judge_result else "error"
        ),
        "judge_error": judge_error,
        "judge": judge_result,
        "abstention": abstention_result,
        "citations": citation_result,
        "hallucinations": hallucination_result,
        "overall_passed": overall_passed,
    }
