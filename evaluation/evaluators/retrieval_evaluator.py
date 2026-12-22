
import re
from typing import Any


NUMBER_WORDS = {
    "zero": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ten": "10",
}


def normalize_text(text: str) -> str:
    text = text.lower()

    for word, number in NUMBER_WORDS.items():
        text = re.sub(rf"\b{word}\b", number, text)

    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def evidence_match_details(
    supporting_evidence: str,
    candidate_content: str,
) -> dict[str, Any]:

    expected = normalize_text(supporting_evidence)
    actual = normalize_text(candidate_content)

    if not expected or not actual:
        return {
            "matched": False,
            "token_overlap": 0.0,
            "missing_numbers": [],
        }

    expected_tokens = set(expected.split())
    actual_tokens = set(actual.split())

    matched_tokens = expected_tokens.intersection(actual_tokens)

    overlap = len(matched_tokens) / len(expected_tokens)

    expected_numbers = {
        token for token in expected_tokens if token.isdigit()
    }

    missing_numbers = sorted(
        expected_numbers - actual_tokens
    )

    matched = (
        overlap >= 0.70
        and not missing_numbers
    )

    return {
        "matched": matched,
        "token_overlap": round(overlap, 4),
        "missing_numbers": missing_numbers,
    }


def evidence_matches(
    supporting_evidence: str,
    candidate_content: str,
) -> bool:

    return evidence_match_details(
        supporting_evidence,
        candidate_content,
    )["matched"]


def evaluate_retrieval(
    test_cases: list[dict[str, Any]],
    retrieval_results: list[dict[str, Any]],
    k: int = 5,
) -> dict[str, Any]:

    if k < 1:
        raise ValueError("k must be at least 1.")

    result_lookup = {
        result["id"]: result
        for result in retrieval_results
    }

    case_results = []

    for case in test_cases:

        if case.get("expected_behavior") != "answer":
            continue

        evidence_items = case.get("evidence", [])

        if not evidence_items:
            continue

        result = result_lookup.get(case["id"])

        if result is None:
            continue

        candidates = result.get(
            "all_candidates",
            result.get("top_candidates", []),
        )

        # Remove duplicate chunk IDs.
        ranked_candidates = []
        seen_chunk_ids = set()

        for candidate in candidates:

            chunk_id = candidate.get("chunk_id")

            if chunk_id is not None:

                if chunk_id in seen_chunk_ids:
                    continue

                seen_chunk_ids.add(chunk_id)

            ranked_candidates.append(candidate)

        ranked_candidates = ranked_candidates[:k]

        matched_evidence_indices = set()
        relevant_candidate_ranks = []

        # Detailed evidence matching diagnostics.
        match_details = []

        for rank, candidate in enumerate(
            ranked_candidates,
            start=1
        ):

            candidate_relevant = False

            for evidence_index, evidence in enumerate(evidence_items):

                expected_doc_id = evidence.get(
                    "current_database_document_id"
                )

                supporting_text = evidence.get(
                    "supporting_evidence",
                    ""
                )

                # Evidence must belong to the expected document.
                if candidate.get("document_id") != expected_doc_id:
                    continue

                match_result = evidence_match_details(
                    supporting_text,
                    candidate.get("content", ""),
                )

                if match_result["matched"]:

                    matched_evidence_indices.add(evidence_index)
                    candidate_relevant = True

                    match_details.append({
                        "evidence_index": evidence_index,
                        "expected_document_id": expected_doc_id,
                        "supporting_evidence": supporting_text,
                        "candidate_rank": rank,
                        "candidate_chunk_id": candidate.get("chunk_id"),
                        "candidate_document_id": candidate.get(
                            "document_id"
                        ),
                        "candidate_score": candidate.get("score"),
                        "token_overlap": match_result["token_overlap"],
                        "candidate_content": candidate.get("content", ""),
                    })

            if candidate_relevant:
                relevant_candidate_ranks.append(rank)

        # Identify expected evidence that was not found.
        unmatched_evidence = []

        for evidence_index, evidence in enumerate(evidence_items):

            if evidence_index not in matched_evidence_indices:

                unmatched_evidence.append({
                    "evidence_index": evidence_index,
                    "expected_document_id": evidence.get(
                        "current_database_document_id"
                    ),
                    "supporting_evidence": evidence.get(
                        "supporting_evidence",
                        ""
                    ),
                })

        matched_count = len(matched_evidence_indices)
        evidence_total = len(evidence_items)

        hit = matched_count > 0

        # Fixed denominator K: missing positions count as non-relevant.
        precision = len(relevant_candidate_ranks) / k

        recall = matched_count / evidence_total

        reciprocal_rank = (
            1.0 / min(relevant_candidate_ranks)
            if relevant_candidate_ranks
            else 0.0
        )

        case_results.append({

            "id": case["id"],

            "expected_evidence_count": evidence_total,
            "matched_evidence_count": matched_count,

            "relevant_chunks_at_k": len(
                relevant_candidate_ranks
            ),

            "hit": hit,

            "precision_at_k": round(precision, 4),
            "evidence_recall_at_k": round(recall, 4),
            "reciprocal_rank_at_k": round(
                reciprocal_rank,
                4
            ),

            # Diagnostic information.
            "matched_evidence": match_details,
            "unmatched_evidence": unmatched_evidence,
        })

    total = len(case_results)

    if total == 0:

        return {
            "k": k,
            "total_evaluated": 0,
            "hit_rate_at_k": 0.0,
            "mean_precision_at_k": 0.0,
            "mean_evidence_recall_at_k": 0.0,
            "mrr_at_k": 0.0,
            "case_results": [],
        }

    return {

        "k": k,
        "total_evaluated": total,

        "hit_rate_at_k": round(
            sum(item["hit"] for item in case_results) / total,
            4
        ),

        "mean_precision_at_k": round(
            sum(
                item["precision_at_k"]
                for item in case_results
            ) / total,
            4
        ),

        "mean_evidence_recall_at_k": round(
            sum(
                item["evidence_recall_at_k"]
                for item in case_results
            ) / total,
            4
        ),

        "mrr_at_k": round(
            sum(
                item["reciprocal_rank_at_k"]
                for item in case_results
            ) / total,
            4
        ),

        "case_results": case_results,
    }
