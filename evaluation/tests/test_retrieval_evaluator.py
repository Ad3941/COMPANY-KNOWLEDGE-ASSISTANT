
from evaluation.evaluators.retrieval_evaluator import evaluate_retrieval


def make_case(evidence):
    return {
        "id": "GOLD-TEST",
        "expected_behavior": "answer",
        "evidence": evidence,
    }


def make_candidate(chunk_id, document_id, content):
    return {
        "chunk_id": chunk_id,
        "document_id": document_id,
        "content": content,
    }


def make_evidence(document_id, text):
    return {
        "current_database_document_id": document_id,
        "supporting_evidence": text,
    }


def test_equivalent_evidence_is_recognized():
    cases = [make_case([
        make_evidence(10, "The annual leave allowance is 14 days")
    ])]

    results = [{
        "id": "GOLD-TEST",
        "top_candidates": [
            make_candidate(
                1, 10,
                "Employees receive 14 days of annual leave allowance."
            )
        ],
    }]

    result = evaluate_retrieval(cases, results, k=5)

    assert result["hit_rate_at_k"] == 1.0
    assert result["mean_evidence_recall_at_k"] == 1.0
    assert result["mrr_at_k"] == 1.0


def test_wrong_document_is_not_a_hit():
    cases = [make_case([
        make_evidence(10, "The annual leave allowance is 14 days")
    ])]

    results = [{
        "id": "GOLD-TEST",
        "top_candidates": [
            make_candidate(
                1, 11,
                "The annual leave allowance is 14 days."
            )
        ],
    }]

    result = evaluate_retrieval(cases, results, k=5)

    assert result["hit_rate_at_k"] == 0.0
    assert result["mean_evidence_recall_at_k"] == 0.0
    assert result["mrr_at_k"] == 0.0


def test_irrelevant_chunk_is_not_evidence():
    cases = [make_case([
        make_evidence(10, "The annual leave allowance is 14 days")
    ])]

    results = [{
        "id": "GOLD-TEST",
        "top_candidates": [
            make_candidate(1, 10, "The product costs 4500 rupees.")
        ],
    }]

    result = evaluate_retrieval(cases, results, k=5)

    assert result["hit_rate_at_k"] == 0.0


def test_rank_two_evidence_has_lower_reciprocal_rank():
    cases = [make_case([
        make_evidence(10, "The annual leave allowance is 14 days")
    ])]

    results = [{
        "id": "GOLD-TEST",
        "top_candidates": [
            make_candidate(1, 11, "Unrelated information about products."),
            make_candidate(2, 10, "Annual leave allowance is 14 days."),
        ],
    }]

    result = evaluate_retrieval(cases, results, k=5)

    assert result["mrr_at_k"] == 0.5


def test_precision_at_k():
    cases = [make_case([
        make_evidence(10, "The annual leave allowance is 14 days")
    ])]

    results = [{
        "id": "GOLD-TEST",
        "top_candidates": [
            make_candidate(1, 10, "Annual leave allowance is 14 days."),
            make_candidate(2, 11, "Unrelated product information."),
        ],
    }]

    result = evaluate_retrieval(cases, results, k=2)

    assert result["mean_precision_at_k"] == 0.5


def test_recall_at_k_for_multiple_evidence_items():
    cases = [make_case([
        make_evidence(10, "The annual leave allowance is 14 days"),
        make_evidence(12, "Achieved 91.46 percent code coverage"),
    ])]

    results = [{
        "id": "GOLD-TEST",
        "top_candidates": [
            make_candidate(1, 10, "Annual leave allowance is 14 days."),
            make_candidate(2, 12, "Achieved 91.46 percent code coverage."),
        ],
    }]

    result = evaluate_retrieval(cases, results, k=2)

    assert result["mean_evidence_recall_at_k"] == 1.0
    assert result["mrr_at_k"] == 1.0


def test_mrr_uses_earliest_relevant_candidate():
    cases = [make_case([
        make_evidence(10, "The annual leave allowance is 14 days"),
        make_evidence(12, "Achieved 91.46 percent code coverage"),
    ])]

    results = [{
        "id": "GOLD-TEST",
        "top_candidates": [
            make_candidate(1, 11, "Unrelated information."),
            make_candidate(2, 12, "Achieved 91.46 percent code coverage."),
            make_candidate(3, 10, "Annual leave allowance is 14 days."),
        ],
    }]

    result = evaluate_retrieval(cases, results, k=3)

    assert result["mrr_at_k"] == 0.5


def test_duplicate_chunk_is_not_counted_twice():
    cases = [make_case([
        make_evidence(10, "The annual leave allowance is 14 days")
    ])]

    results = [{
        "id": "GOLD-TEST",
        "top_candidates": [
            make_candidate(1, 10, "Annual leave allowance is 14 days."),
            make_candidate(1, 10, "Annual leave allowance is 14 days."),
        ],
    }]

    result = evaluate_retrieval(cases, results, k=2)

    assert result["mean_precision_at_k"] == 0.5
    assert result["mean_evidence_recall_at_k"] == 1.0


def test_non_answer_cases_are_excluded_from_retrieval_metrics():
    cases = [{
        "id": "GOLD-TEST",
        "expected_behavior": "abstain",
        "evidence": [],
    }]

    result = evaluate_retrieval(cases, [], k=5)

    assert result["total_evaluated"] == 0
    assert result["hit_rate_at_k"] == 0.0
