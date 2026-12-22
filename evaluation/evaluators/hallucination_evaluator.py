
from evaluation.evaluators.retrieval_evaluator import evidence_match_details


def evaluate_hallucinations(
    expected_evidence: list[dict],
    retrieved_chunks: list[dict],
    judge_result: dict | None = None,
) -> dict:

    evidence_checks = []

    for evidence in expected_evidence:

        supporting_text = evidence.get(
            "supporting_evidence", ""
        )

        best_match = {
            "matched": False,
            "token_overlap": 0.0,
            "missing_numbers": [],
        }

        for chunk in retrieved_chunks:

            content = chunk.get("content", "")

            match = evidence_match_details(
                supporting_text,
                content,
            )

            if match["token_overlap"] > best_match["token_overlap"]:
                best_match = match

            if match["matched"]:
                break

        evidence_checks.append({
            "source_file": evidence.get("source_file"),
            "supporting_evidence": supporting_text,
            "matched": best_match["matched"],
            "token_overlap": best_match["token_overlap"],
            "missing_numbers": best_match["missing_numbers"],
        })

    matched_count = sum(
        item["matched"] for item in evidence_checks
    )

    unsupported_claims = []

    if judge_result:
        unsupported_claims = judge_result.get(
            "unsupported_claims", []
        )

    judge_hallucination_score = (
        judge_result.get("hallucination")
        if judge_result else None
    )

    hallucination_detected = (
        bool(unsupported_claims)
        or (
            judge_hallucination_score is not None
            and judge_hallucination_score >= 0.5
        )
    )

    return {
        "expected_evidence_count": len(evidence_checks),
        "matched_evidence_count": matched_count,
        "evidence_checks": evidence_checks,
        "unsupported_claims": unsupported_claims,
        "judge_hallucination_score": judge_hallucination_score,
        "hallucination_detected": hallucination_detected,
        "explanation": (
            "The judge identified unsupported claims or a high hallucination score."
            if hallucination_detected
            else "No hallucination was flagged by the judge."
        ),
    }
