
from evaluation.evaluators.abstention_evaluator import evaluate_abstention
from evaluation.evaluators.citation_evaluator import evaluate_citations
from evaluation.evaluators.hallucination_evaluator import evaluate_hallucinations
from evaluation.evaluators import answer_evaluator


DOCUMENT = "Employee_Handbook.pdf"

CHUNK = {
    "document_id": 10,
    "chunk_id": 101,
    "document_name": DOCUMENT,
    "content": "Employees receive 20 days of annual leave.",
}


def test_abstention_accepts_exact_not_found_message():
    result = evaluate_abstention(
        "abstain",
        "Information not found in uploaded documents.",
    )

    assert result["passed"] is True


def test_abstention_rejects_incorrect_abstention_message():
    result = evaluate_abstention(
        "abstain",
        "I do not know.",
    )

    assert result["passed"] is False


def test_clarification_requires_a_clarifying_question():
    result = evaluate_abstention(
        "clarify",
        "Which product and plan are you asking about?",
    )

    assert result["passed"] is True


def test_citation_accepts_retrieved_document_reference():
    result = evaluate_citations(
        f"According to {DOCUMENT}, employees receive 20 days of annual leave.",
        [CHUNK],
    )

    assert result["passed"] is True
    assert result["metadata_valid"] is True
    assert result["referenced_document_count"] == 1


def test_citation_rejects_unknown_document_reference():
    result = evaluate_citations(
        "According to Unknown_Document.pdf, employees receive 20 days of leave.",
        [CHUNK],
    )

    assert result["passed"] is False
    assert "Unknown_Document.pdf" in result["invalid_document_references"]


def test_hallucination_evaluator_matches_retrieved_evidence():
    result = evaluate_hallucinations(
        expected_evidence=[
            {
                "source_file": DOCUMENT,
                "supporting_evidence": "Employees receive 20 days of annual leave.",
            }
        ],
        retrieved_chunks=[CHUNK],
    )

    assert result["matched_evidence_count"] == 1
    assert result["hallucination_detected"] is False


def test_answer_evaluator_uses_mocked_judge(monkeypatch):
    case = {
        "id": "TEST-001",
        "question": "How many days of annual leave do employees receive?",
        "expected_behavior": "answer",
        "reference_answer": "Employees receive 20 days of annual leave.",
        "evidence": [
            {
                "source_file": DOCUMENT,
                "supporting_evidence": "Employees receive 20 days of annual leave.",
            }
        ],
    }

    mocked_judge_result = {
        "correctness": 1.0,
        "relevance": 1.0,
        "faithfulness": 1.0,
        "hallucination": 0.0,
        "pass": True,
        "explanation": "The answer is supported by the retrieved evidence.",
        "unsupported_claims": [],
    }

    def mock_judge(**kwargs):
        return mocked_judge_result

    monkeypatch.setattr(
        answer_evaluator,
        "evaluate_answer_with_judge",
        mock_judge,
    )

    result = answer_evaluator.evaluate_answer(
        case=case,
        generated_answer=(
            f"According to {DOCUMENT}, employees receive "
            "20 days of annual leave."
        ),
        retrieved_chunks=[CHUNK],
    )

    assert result["judge_status"] == "success"
    assert result["abstention"]["passed"] is True
    assert result["citations"]["passed"] is True
    assert result["overall_passed"] is True


def test_answer_evaluator_records_judge_error(monkeypatch):
    case = {
        "id": "TEST-002",
        "question": "How many days of annual leave do employees receive?",
        "expected_behavior": "answer",
        "reference_answer": "20 days.",
        "evidence": [],
    }

    def failing_judge(**kwargs):
        raise RuntimeError("Mock judge failure")

    monkeypatch.setattr(
        answer_evaluator,
        "evaluate_answer_with_judge",
        failing_judge,
    )

    result = answer_evaluator.evaluate_answer(
        case=case,
        generated_answer="Employees receive 20 days.",
        retrieved_chunks=[],
    )

    assert result["judge_status"] == "error"
    assert result["judge_error"] == "Mock judge failure"
    assert result["overall_passed"] is False
