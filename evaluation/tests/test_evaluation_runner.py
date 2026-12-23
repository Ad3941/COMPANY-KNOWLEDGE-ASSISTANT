
import json
from pathlib import Path

import pytest

from evaluation.runner import run_evaluation as runner


def make_validation_report(valid=True):
    return {
        "valid": valid,
        "dataset_name": "Company Knowledge Assistant RAG Golden Dataset",
        "version": "1.0",
        "total_cases": 1,
        "category_counts": {"simple_factual": 1},
        "behaviour_counts": {"answer": 1},
        "evidence_entries": 1,
        "source_document_ids": [10],
    }


def make_retrieval_result(case):
    return {
        "id": case["id"],
        "category": case["category"],
        "question": case["question"],
        "expected_behavior": case["expected_behavior"],
        "top_k": 8,
        "similarity_threshold": 0.40,
        "best_similarity_score": 0.75,
        "threshold_met": True,
        "retrieval_status": "Threshold met",
        "failure_reason": None,
        "retrieval_latency_seconds": 0.01,
        "retrieved_count": 1,
        "response_generation_status": "Success",
        "top_candidates": [],
        "all_candidates": [],
        "retrieved_chunks": [],
    }


def make_answer_result(case):
    return {
        "id": case["id"],
        "expected_behavior": case["expected_behavior"],
        "generated_answer": "Example answer.",
        "judge_status": "success",
        "judge_error": None,
        "judge": {
            "correctness": 1.0,
            "relevance": 1.0,
            "faithfulness": 1.0,
            "hallucination": 0.0,
            "pass": True,
        },
        "abstention": {"passed": True},
        "citations": {"passed": True},
        "hallucinations": {"hallucination_detected": False},
        "overall_passed": True,
        "evaluation_latency_seconds": 0.01,
        "evaluation_error": None,
    }


def make_test_dataset():
    return {
        "dataset_name": "Company Knowledge Assistant RAG Golden Dataset",
        "version": "1.0",
        "test_cases": [
            {
                "id": "TEST-001",
                "category": "simple_factual",
                "question": "What is the company name?",
                "expected_behavior": "answer",
            }
        ],
    }


def test_dataset_validation_happens_before_database_access(
    monkeypatch,
    tmp_path,
):
    events = []

    dataset_path = tmp_path / "dataset.json"
    dataset_path.write_text(
        json.dumps(make_test_dataset()),
        encoding="utf-8",
    )

    class FakeDatabase:
        def close(self):
            events.append("database_closed")

    monkeypatch.setattr(runner, "DATASET_PATH", dataset_path)

    def fake_validate(path):
        events.append("dataset_validated")
        return make_validation_report()

    def fake_get_connection():
        events.append("database_connected")
        return FakeDatabase()

    monkeypatch.setattr(runner, "validate_dataset", fake_validate)
    monkeypatch.setattr(runner, "get_connection", fake_get_connection)

    monkeypatch.setattr(
        runner,
        "retrieve_for_case",
        lambda db, case: make_retrieval_result(case),
    )

    monkeypatch.setattr(
        runner,
        "evaluate_answer_for_case",
        lambda case, result: make_answer_result(case),
    )

    monkeypatch.setattr(
        runner,
        "evaluate_retrieval",
        lambda **kwargs: {
            "hit_rate_at_k": 1.0,
            "mean_precision_at_k": 1.0,
            "mean_evidence_recall_at_k": 1.0,
            "mrr_at_k": 1.0,
            "case_results": [],
        },
    )

    evaluation = runner.run_evaluation()

    assert events[0] == "dataset_validated"
    assert events[1] == "database_connected"
    assert events[-1] == "database_closed"

    assert len(evaluation["retrieval_results"]) == 1
    assert len(evaluation["answer_results"]) == 1


def test_invalid_dataset_stops_before_database_access(
    monkeypatch,
    tmp_path,
):
    dataset_path = tmp_path / "dataset.json"
    dataset_path.write_text(
        json.dumps(make_test_dataset()),
        encoding="utf-8",
    )

    monkeypatch.setattr(runner, "DATASET_PATH", dataset_path)

    monkeypatch.setattr(
        runner,
        "validate_dataset",
        lambda path: make_validation_report(valid=False),
    )

    def unexpected_database_connection():
        pytest.fail("Database must not be accessed for an invalid dataset.")

    monkeypatch.setattr(
        runner,
        "get_connection",
        unexpected_database_connection,
    )

    with pytest.raises(ValueError, match="Dataset validation failed"):
        runner.run_evaluation()


def test_runner_saves_integrated_results_in_separate_folder(
    monkeypatch,
    tmp_path,
):
    metadata = {
        "run_id": "test-run-001",
        "execution_date": "2026-12-22T00:00:00+00:00",
        "dataset_name": "Test dataset",
        "dataset_version": "1.0",
    }

    retrieval_result = {
        "id": "TEST-001",
        "category": "simple_factual",
        "question": "What is the company name?",
        "expected_behavior": "answer",
        "top_k": 8,
        "similarity_threshold": 0.40,
        "best_similarity_score": 0.75,
        "threshold_met": True,
        "retrieval_status": "Threshold met",
        "failure_reason": None,
        "retrieval_latency_seconds": 0.01,
        "retrieved_count": 0,
        "response_generation_status": "Success",
        "retrieved_chunks": [],
    }

    answer_result = make_answer_result({
        "id": "TEST-001",
        "expected_behavior": "answer",
    })

    evaluation = {
        "metadata": metadata,
        "validation_report": make_validation_report(),
        "retrieval_results": [retrieval_result],
        "answer_results": [answer_result],
        "retrieval_metrics": {
            "hit_rate_at_k": 1.0,
            "mean_precision_at_k": 1.0,
            "mean_evidence_recall_at_k": 1.0,
            "mrr_at_k": 1.0,
            "case_results": [],
        },
        "answer_metrics": {
            "total_cases": 1,
            "overall_passed": 1,
            "overall_failed": 0,
            "overall_pass_rate": 1.0,
            "answerable_cases": 1,
            "abstain_cases": 0,
            "clarify_cases": 0,
            "abstention_accuracy": None,
            "clarification_accuracy": None,
            "citation_pass_rate": 1.0,
            "hallucination_rate": 0.0,
            "judge_success_count": 1,
            "judge_error_count": 0,
            "generation_failure_count": 0,
            "evaluation_failure_count": 0,
            "judge_average_scores": {},
            "mean_generation_latency_seconds": 0.01,
            "mean_evaluation_latency_seconds": 0.01,
        },
    }

    monkeypatch.setattr(runner, "RESULTS_ROOT", tmp_path / "results")

    runner.save_results(evaluation)

    output_dir = tmp_path / "results" / "test-run-001"

    assert output_dir.exists()

    expected_files = [
        "dataset_validation.json",
        "retrieval_results.json",
        "retrieval_results.csv",
        "retrieval_metrics.json",
        "retrieval_metrics.csv",
        "answer_evaluation_results.json",
        "answer_evaluation_results.csv",
        "answer_evaluation_metrics.json",
        "run_metadata.json",
    ]

    for filename in expected_files:
        assert (output_dir / filename).is_file()

    saved_metadata = json.loads(
        (output_dir / "run_metadata.json").read_text(
            encoding="utf-8"
        )
    )

    assert saved_metadata["run_id"] == "test-run-001"


def test_saving_same_run_twice_does_not_overwrite_results(
    monkeypatch,
    tmp_path,
):
    metadata = {"run_id": "duplicate-run"}

    monkeypatch.setattr(
        runner,
        "RESULTS_ROOT",
        tmp_path / "results",
    )

    first_dir = runner.get_run_results_dir(metadata)
    first_dir.mkdir(parents=True)

    with pytest.raises(FileExistsError):
        runner.save_results({
            "metadata": metadata,
            "retrieval_results": [],
            "answer_results": [],
            "retrieval_metrics": {},
            "answer_metrics": {},
            "validation_report": {},
        })

def test_retry_succeeds_after_temporary_503(monkeypatch):

    calls = []
    waits = []

    monkeypatch.setattr(
        runner,
        "MIN_API_INTERVAL_SECONDS",
        0,
    )

    monkeypatch.setattr(
        runner.time,
        "sleep",
        lambda seconds: waits.append(seconds),
    )

    def temporary_failure():

        calls.append(1)

        if len(calls) == 1:
            raise RuntimeError("503 UNAVAILABLE")

        return "Success"

    result = runner.call_with_rate_limit_retry(
        temporary_failure
    )

    assert result == "Success"
    assert len(calls) == 2
    assert 15 in waits


def test_retry_stops_after_three_503_failures(monkeypatch):

    calls = []
    waits = []

    monkeypatch.setattr(
        runner,
        "MIN_API_INTERVAL_SECONDS",
        0,
    )

    monkeypatch.setattr(
        runner.time,
        "sleep",
        lambda seconds: waits.append(seconds),
    )

    def permanent_failure():

        calls.append(1)

        raise RuntimeError("503 UNAVAILABLE")

    with pytest.raises(RuntimeError, match="503 UNAVAILABLE"):

        runner.call_with_rate_limit_retry(
            permanent_failure
        )

    assert len(calls) == 3
    assert 15 in waits
    assert 30 in waits


def test_daily_quota_error_stops_without_retry(monkeypatch):

    calls = []

    monkeypatch.setattr(
        runner,
        "MIN_API_INTERVAL_SECONDS",
        0,
    )

    def daily_quota_failure():

        calls.append(1)

        raise RuntimeError(
            "Gemini requests per day limit exceeded"
        )

    with pytest.raises(runner.DailyQuotaExhausted):

        runner.call_with_rate_limit_retry(
            daily_quota_failure
        )

    assert len(calls) == 1


def test_ordinary_error_is_not_retried(monkeypatch):

    calls = []

    monkeypatch.setattr(
        runner,
        "MIN_API_INTERVAL_SECONDS",
        0,
    )

    def ordinary_failure():

        calls.append(1)

        raise ValueError("Invalid input")

    with pytest.raises(ValueError, match="Invalid input"):

        runner.call_with_rate_limit_retry(
            ordinary_failure
        )

    assert len(calls) == 1
