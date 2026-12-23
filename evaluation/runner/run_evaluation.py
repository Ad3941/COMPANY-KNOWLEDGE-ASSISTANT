
import sys
import json
import csv
import subprocess
import time
import re

from pathlib import Path
from datetime import datetime, timezone
from statistics import mean
from uuid import uuid4

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


from app.database.connection import get_connection
from app.services.retriever import retrieve_relevant_chunks
from app.services.prompt_builder import (
    build_rag_prompt,
    NOT_FOUND_MESSAGE,
)
from app.services.llm_service import (
    generate_answer,
    MODEL_NAME,
)

from evaluation.validators.dataset_validator import validate_dataset
from evaluation.evaluators.retrieval_evaluator import evaluate_retrieval
from evaluation.evaluators.answer_evaluator import evaluate_answer

DATASET_PATH = (
    PROJECT_ROOT
    / "evaluation"
    / "datasets"
    / "rag_golden_dataset_v1.json"
)

RESULTS_ROOT = (
    PROJECT_ROOT
    / "evaluation"
    / "results"
    / "integrated_answer_run"
)

ALLOWED_DOCUMENT_IDS = {10, 11, 12, 13, 14}

TOP_K = 8
SIMILARITY_THRESHOLD = 0.40
SEARCH_LIMIT = 113

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

class DailyQuotaExhausted(Exception):
    pass

_last_api_call_time = 0.0
MIN_API_INTERVAL_SECONDS = 4.5


def call_with_rate_limit_retry(function, *args):

    global _last_api_call_time

    for attempt in range(3):

        elapsed = time.monotonic() - _last_api_call_time
        wait = MIN_API_INTERVAL_SECONDS - elapsed

        if wait > 0:
            time.sleep(wait)

        try:
            _last_api_call_time = time.monotonic()
            return function(*args)

        except Exception as exc:

            message = str(exc).lower()

            daily_limit = (
                "requests per day" in message
                or "rpd" in message
                or "daily limit" in message
                or "per day limit" in message
                or "per_day" in message
            )

            if daily_limit:
                raise DailyQuotaExhausted(str(exc)) from exc

            rate_limit = (
                "rate_limit" in message
                or "rate limit" in message
                or "tokens per minute" in message
                or "tpm" in message
                or "429" in message
                or "resource_exhausted" in message
            )

            service_unavailable = (
                "503" in message
                or "unavailable" in message
                or "service unavailable" in message
            )

            if not (rate_limit or service_unavailable):
                raise

            if attempt == 2:
                raise

            if service_unavailable:

                wait_seconds = 15 * (attempt + 1)
                error_type = "Gemini service unavailable"

            else:

                match = re.search(
                    r"try again in ([0-9.]+)s",
                    message,
                )

                wait_seconds = (
                    float(match.group(1)) + 2
                    if match
                    else 10 * (attempt + 1)
                )

                error_type = "Gemini rate limit"

            wait_seconds = min(wait_seconds, 60)

            print(
                f"{error_type}. "
                f"Retrying in {wait_seconds:.1f} seconds."
            )

            time.sleep(wait_seconds)

    raise RuntimeError("Gemini retry attempts exhausted.")



def build_skipped_answer_result(case):

    return {
        "id": case["id"],
        "expected_behavior": case["expected_behavior"],
        "generated_answer": None,
        "judge_status": "Skipped - daily quota exhausted",
        "judge_error": None,
        "judge": None,
        "abstention": None,
        "citations": None,
        "hallucinations": None,
        "overall_passed": False,
        "evaluation_latency_seconds": 0.0,
        "evaluation_error": "Groq daily request quota exhausted.",
        "failure_type": "infrastructure",
        "quality_evaluated": False,
        "quota_exhausted": True,
    }

def get_git_commit():

    try:

        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )

        return result.stdout.strip()

    except Exception:
        return None


def build_run_metadata(dataset, validation_report):

    return {
        "run_id": str(uuid4()),
        "execution_date": datetime.now(
            timezone.utc
        ).isoformat(),
        "dataset_name": dataset.get("dataset_name"),
        "dataset_version": dataset.get("version"),
        "dataset_validation": {
            "valid": validation_report["valid"],
            "total_cases": validation_report["total_cases"],
            "category_counts": validation_report["category_counts"],
            "behaviour_counts": validation_report["behaviour_counts"],
            "evidence_entries": validation_report["evidence_entries"],
        },
        "git_commit": get_git_commit(),
        "embedding_model": EMBEDDING_MODEL,
        "llm_model": MODEL_NAME,
        "top_k": TOP_K,
        "similarity_threshold": SIMILARITY_THRESHOLD,
        "search_limit": SEARCH_LIMIT,
        "allowed_document_ids": sorted(
            ALLOWED_DOCUMENT_IDS
        ),
    }


def get_run_results_dir(metadata):

    return RESULTS_ROOT / metadata["run_id"]




def calculate_latency_metrics(
    total_execution_seconds,
    retrieval_results,
    answer_results,
    total_cases,
):
    retrieval_seconds = sum(
        result.get("retrieval_latency_seconds", 0.0) or 0.0
        for result in retrieval_results
    )
    generation_seconds = sum(
        result.get("generation_latency_seconds", 0.0) or 0.0
        for result in retrieval_results
    )
    evaluation_seconds = sum(
        result.get("evaluation_latency_seconds", 0.0) or 0.0
        for result in answer_results
    )

    measured_phase_seconds = (
        retrieval_seconds + generation_seconds + evaluation_seconds
    )

    return {
        "total_execution_seconds": round(total_execution_seconds, 4),
        "average_seconds_per_case": round(
            total_execution_seconds / total_cases, 4
        ) if total_cases else 0.0,
        "retrieval_time_seconds": round(retrieval_seconds, 4),
        "generation_time_seconds": round(generation_seconds, 4),
        "evaluation_time_seconds": round(evaluation_seconds, 4),
        "other_overhead_seconds": round(
            max(0.0, total_execution_seconds - measured_phase_seconds), 4
        ),
        "total_cases": total_cases,
        "timing_scope": (
            "Wall-clock time for dataset validation, all case processing, "
            "and metric calculation; excludes result-file saving."
        ),
    }

# --------------------------------------------------
# RETRIEVAL EVALUATION
# --------------------------------------------------

def retrieve_for_case(db, case):

    question = case["question"]

    start_time = time.perf_counter()

    chunks = retrieve_relevant_chunks(
        db,
        question,
        top_k=SEARCH_LIMIT,
        threshold=SIMILARITY_THRESHOLD,
    )

    retrieval_latency = (
        time.perf_counter() - start_time
    )

    candidates = [
        chunk for chunk in chunks
        if chunk["document_id"] in ALLOWED_DOCUMENT_IDS
    ]

    candidates.sort(
        key=lambda chunk: chunk["score"],
        reverse=True,
    )

    top_candidates = candidates[:TOP_K]

    retrieved_chunks = [
        chunk for chunk in candidates
        if chunk["passed_threshold"]
    ][:TOP_K]

    best_score = (
        candidates[0]["score"]
        if candidates else None
    )

    threshold_met = (
        best_score is not None
        and best_score >= SIMILARITY_THRESHOLD
    )

    if not candidates:

        retrieval_status = "No eligible candidates found"

        failure_reason = (
            "No candidates from approved documents "
            "were returned by FAISS."
        )

    elif not threshold_met:

        retrieval_status = "Threshold not met"

        failure_reason = (
            "Best similarity score is below "
            "the configured threshold."
        )

    else:

        retrieval_status = "Threshold met"
        failure_reason = None

    return {
        "id": case["id"],
        "category": case["category"],
        "question": question,
        "expected_behavior": case["expected_behavior"],
        "top_k": TOP_K,
        "similarity_threshold": SIMILARITY_THRESHOLD,
        "best_similarity_score": best_score,
        "threshold_met": threshold_met,
        "retrieval_status": retrieval_status,
        "failure_reason": failure_reason,
        "retrieval_latency_seconds": retrieval_latency,
        "retrieved_count": len(retrieved_chunks),
        "response_generation_status": "Pending",
        "top_candidates": top_candidates,
        "all_candidates": candidates,
        "retrieved_chunks": retrieved_chunks,
    }


# --------------------------------------------------
# ANSWER GENERATION AND EVALUATION
# --------------------------------------------------

def evaluate_answer_for_case(case, retrieval_result):

    retrieved_chunks = retrieval_result["retrieved_chunks"]

    generated_answer = None
    generation_error = None
    generation_latency = 0.0

    if not retrieved_chunks:

        generated_answer = NOT_FOUND_MESSAGE

        generation_status = (
            "Abstained - no chunks passed retrieval threshold"
        )

    else:

        start_time = time.perf_counter()

        try:

            prompt = build_rag_prompt(
                case["question"],
                retrieved_chunks,
                [],
            )

            generated_answer = call_with_rate_limit_retry(
                generate_answer,
                prompt,
            )

            generation_status = "Success"

        except DailyQuotaExhausted as exc:

            generation_error = str(exc)
            generation_status = "Daily quota exhausted"

        except Exception as exc:

            generation_error = str(exc)
            generation_status = "Error"

        finally:

            generation_latency = (
                time.perf_counter() - start_time
            )

    retrieval_result["response_generation_status"] = (
        generation_status
    )

    retrieval_result["generation_latency_seconds"] = (
        generation_latency
    )

    retrieval_result["generation_error"] = generation_error

    if generation_error:

        quota_exhausted = (
            generation_status == "Daily quota exhausted"
        )

        return {
            "id": case["id"],
            "expected_behavior": case["expected_behavior"],
            "generated_answer": None,
            "judge_status": (
                "Daily quota exhausted"
                if quota_exhausted
                else "Generation failed"
            ),
            "judge_error": None,
            "judge": None,
            "abstention": None,
            "citations": None,
            "hallucinations": None,
            "overall_passed": False,
            "evaluation_latency_seconds": 0.0,
            "evaluation_error": generation_error,
            "failure_type": "infrastructure",
            "quality_evaluated": False,
            "quota_exhausted": quota_exhausted,
        }

    evaluation_start = time.perf_counter()

    try:

        answer_result = call_with_rate_limit_retry(
            evaluate_answer,
            case,
            generated_answer,
            retrieved_chunks,
        )

        answer_result["evaluation_latency_seconds"] = (
            time.perf_counter() - evaluation_start
        )

        answer_result["evaluation_error"] = None
        answer_result["failure_type"] = None
        answer_result["quality_evaluated"] = True
        answer_result["quota_exhausted"] = False

    except DailyQuotaExhausted as exc:

        answer_result = {
            "id": case["id"],
            "expected_behavior": case["expected_behavior"],
            "generated_answer": generated_answer,
            "judge_status": "Daily quota exhausted",
            "judge_error": str(exc),
            "judge": None,
            "abstention": None,
            "citations": None,
            "hallucinations": None,
            "overall_passed": False,
            "evaluation_latency_seconds": (
                time.perf_counter() - evaluation_start
            ),
            "evaluation_error": str(exc),
            "failure_type": "infrastructure",
            "quality_evaluated": False,
            "quota_exhausted": True,
        }

    except Exception as exc:

        answer_result = {
            "id": case["id"],
            "expected_behavior": case["expected_behavior"],
            "generated_answer": generated_answer,
            "judge_status": "Evaluation error",
            "judge_error": str(exc),
            "judge": None,
            "abstention": None,
            "citations": None,
            "hallucinations": None,
            "overall_passed": False,
            "evaluation_latency_seconds": (
                time.perf_counter() - evaluation_start
            ),
            "evaluation_error": str(exc),
            "failure_type": "infrastructure",
            "quality_evaluated": False,
            "quota_exhausted": False,
        }

    return answer_result


# --------------------------------------------------
# ANSWER METRICS
# --------------------------------------------------

def calculate_average(values):

    valid_values = [
        value for value in values
        if isinstance(value, (int, float))
        and not isinstance(value, bool)
    ]

    return (
        round(mean(valid_values), 4)
        if valid_values else None
    )


def calculate_answer_metrics(answer_results):

    total = len(answer_results)

    quality_results = [
        result for result in answer_results
        if result.get("quality_evaluated") is True
    ]

    infrastructure_failures = [
        result for result in answer_results
        if result.get("failure_type") == "infrastructure"
    ]

    successful_judges = [
        result for result in quality_results
        if result.get("judge_status") == "success"
        and result.get("judge")
    ]

    abstain_cases = [
        result for result in quality_results
        if result["expected_behavior"] == "abstain"
    ]

    clarify_cases = [
        result for result in quality_results
        if result["expected_behavior"] == "clarify"
    ]

    answer_cases = [
        result for result in quality_results
        if result["expected_behavior"] == "answer"
    ]

    def count_passed(items, key):

        return sum(
            bool(
                result.get(key)
                and result[key].get("passed")
            )
            for result in items
        )

    judge_scores = {}

    for score_name in (
        "correctness",
        "relevance",
        "faithfulness",
        "hallucination",
    ):

        judge_scores[score_name] = calculate_average([
            result["judge"].get(score_name)
            for result in successful_judges
        ])

    hallucination_results = [
        result for result in quality_results
        if result.get("hallucinations") is not None
    ]

    detected_hallucinations = sum(
        bool(result["hallucinations"]["hallucination_detected"])
        for result in hallucination_results
    )

    citation_results = [
        result for result in quality_results
        if result.get("citations") is not None
    ]

    citation_passed = sum(
        bool(result["citations"]["passed"])
        for result in citation_results
    )

    overall_passed = sum(
        bool(result["overall_passed"])
        for result in quality_results
    )

    quality_total = len(quality_results)

    return {
        "total_cases": total,

        "quality_evaluated_cases": quality_total,

        "evaluation_coverage": (
            round(quality_total / total, 4)
            if total else 0
        ),

        "infrastructure_failure_count": len(
            infrastructure_failures
        ),

        "overall_passed": overall_passed,

        "overall_failed": (
            quality_total - overall_passed
        ),

        "overall_pass_rate": (
            round(overall_passed / quality_total, 4)
            if quality_total else None
        ),

        "answerable_cases": len(answer_cases),
        "abstain_cases": len(abstain_cases),
        "clarify_cases": len(clarify_cases),

        "abstention_accuracy": (
            round(
                count_passed(abstain_cases, "abstention")
                / len(abstain_cases),
                4,
            )
            if abstain_cases else None
        ),

        "clarification_accuracy": (
            round(
                count_passed(clarify_cases, "abstention")
                / len(clarify_cases),
                4,
            )
            if clarify_cases else None
        ),

        "citation_pass_rate": (
            round(
                citation_passed / len(citation_results),
                4,
            )
            if citation_results else None
        ),

        "hallucination_rate": (
            round(
                detected_hallucinations
                / len(hallucination_results),
                4,
            )
            if hallucination_results else None
        ),

        "judge_success_count": len(successful_judges),

        "judge_error_count": sum(
            result.get("judge_status") == "Evaluation error"
            for result in answer_results
        ),

        "generation_failure_count": sum(
            result.get("judge_status") == "Generation failed"
            for result in answer_results
        ),

        "evaluation_failure_count": sum(
            result.get("judge_status") == "Evaluation error"
            for result in answer_results
        ),

        "judge_average_scores": judge_scores,

        "mean_generation_latency_seconds": calculate_average([
            result.get("generation_latency_seconds")
            for result in answer_results
        ]),

        "mean_evaluation_latency_seconds": calculate_average([
            result.get("evaluation_latency_seconds")
            for result in answer_results
        ]),
    }


# --------------------------------------------------
# MAIN EVALUATION RUNNER
# --------------------------------------------------

def run_evaluation():

    run_start_time = time.perf_counter()

    print("=" * 60)
    print("RAG DATASET VALIDATION")
    print("=" * 60)

    validation_report = validate_dataset(DATASET_PATH)

    if not validation_report.get("valid"):
        raise ValueError(
            "Dataset validation failed. "
            "Evaluation was stopped."
        )

    print("Dataset validation: PASSED")
    print(
        f'Test cases: {validation_report["total_cases"]}'
    )

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    test_cases = dataset["test_cases"]

    metadata = build_run_metadata(
        dataset,
        validation_report,
    )

    retrieval_results = []
    answer_results = []

    print("\n" + "=" * 60)
    print("STARTING RETRIEVAL AND ANSWER EVALUATION")
    print("=" * 60)

    db = get_connection()

    quota_exhausted = False

    try:

        for index, case in enumerate(test_cases, start=1):

            print(
                f"\n[{index}/{len(test_cases)}] "
                f'Processing {case["id"]}'
            )

            retrieval_result = retrieve_for_case(
                db,
                case,
            )

            if quota_exhausted:

                answer_result = build_skipped_answer_result(
                    case
                )

            else:

                answer_result = evaluate_answer_for_case(
                    case,
                    retrieval_result,
                )

                if answer_result.get("quota_exhausted"):
                    quota_exhausted = True

                    print(
                        "Gemini daily quota exhausted. "
                        "Remaining answer evaluations will be skipped. "
                        "Retrieval evaluation will continue."
                    )

            retrieval_results.append(retrieval_result)
            answer_results.append(answer_result)

            print(
                f'Best score: '
                f'{retrieval_result["best_similarity_score"]} | '
                f'Retrieved: {retrieval_result["retrieved_count"]} | '
                f'Generation: '
                f'{retrieval_result["response_generation_status"]} | '
                f'Answer evaluation: '
                f'{"PASS" if answer_result["overall_passed"] else "NOT PASSED"}'
            )

    finally:

        db.close()

    retrieval_metrics = evaluate_retrieval(
        test_cases=test_cases,
        retrieval_results=retrieval_results,
        k=TOP_K,
    )

    answer_metrics = calculate_answer_metrics(
        answer_results
    )

    total_execution_seconds = time.perf_counter() - run_start_time
    latency_metrics = calculate_latency_metrics(
        total_execution_seconds=total_execution_seconds,
        retrieval_results=retrieval_results,
        answer_results=answer_results,
        total_cases=len(test_cases),
    )

    print("\n" + "=" * 60)
    print("EVALUATION LATENCY")
    print("=" * 60)
    for metric_name, metric_value in latency_metrics.items():
        if metric_name != "timing_scope":
            print(f"{metric_name}: {metric_value}")
    print(f"Timing scope: {latency_metrics['timing_scope']}")

    return {
        "metadata": metadata,
        "validation_report": validation_report,
        "retrieval_results": retrieval_results,
        "answer_results": answer_results,
        "retrieval_metrics": retrieval_metrics,
        "answer_metrics": answer_metrics,
        "latency_metrics": latency_metrics,
    }


# --------------------------------------------------
# SAVE JSON AND CSV RESULTS
# --------------------------------------------------

def save_results(evaluation):

    metadata = evaluation["metadata"]

    results_dir = get_run_results_dir(metadata)

    results_dir.mkdir(
        parents=True,
        exist_ok=False,
    )

    retrieval_results = evaluation["retrieval_results"]
    answer_results = evaluation["answer_results"]
    retrieval_metrics = evaluation["retrieval_metrics"]
    answer_metrics = evaluation["answer_metrics"]
    latency_metrics = evaluation.get("latency_metrics")
    if latency_metrics is None:
        retrieval_time = sum(
            item.get("retrieval_latency_seconds", 0.0)
            for item in retrieval_results
        )
        generation_time = sum(
            item.get("generation_latency_seconds", 0.0)
            for item in retrieval_results
        )
        evaluation_time = sum(
            item.get("evaluation_latency_seconds", 0.0)
            for item in answer_results
        )
        total_cases = len(retrieval_results)
        total_time = retrieval_time + generation_time + evaluation_time
        latency_metrics = {
            "total_execution_seconds": total_time,
            "average_seconds_per_case": (
                total_time / total_cases if total_cases else 0.0
            ),
            "retrieval_time_seconds": retrieval_time,
            "generation_time_seconds": generation_time,
            "evaluation_time_seconds": evaluation_time,
            "other_overhead_seconds": 0.0,
            "total_cases": total_cases,
            "timing_scope": "Fallback timing calculated from available phase timings.",
        }
    validation_report = evaluation["validation_report"]

    # DATASET VALIDATION JSON

    validation_json = results_dir / "dataset_validation.json"

    with open(validation_json, "w", encoding="utf-8") as file:
        json.dump(
            validation_report,
            file,
            indent=2,
            ensure_ascii=False,
        )

    # RETRIEVAL JSON

    retrieval_json = results_dir / "retrieval_results.json"

    with open(retrieval_json, "w", encoding="utf-8") as file:
        json.dump(
            retrieval_results,
            file,
            indent=2,
            ensure_ascii=False,
        )

    # RETRIEVAL CSV

    retrieval_csv = results_dir / "retrieval_results.csv"

    retrieval_fields = [
        "id",
        "category",
        "question",
        "expected_behavior",
        "top_k",
        "similarity_threshold",
        "best_similarity_score",
        "threshold_met",
        "retrieval_status",
        "failure_reason",
        "retrieval_latency_seconds",
        "retrieved_count",
        "retrieved_document_ids",
        "retrieved_chunk_ids",
        "retrieved_scores",
        "response_generation_status",
    ]

    with open(
        retrieval_csv,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=retrieval_fields,
        )

        writer.writeheader()

        for result in retrieval_results:

            chunks = result["retrieved_chunks"]

            writer.writerow({
                "id": result["id"],
                "category": result["category"],
                "question": result["question"],
                "expected_behavior": result["expected_behavior"],
                "top_k": result["top_k"],
                "similarity_threshold": result["similarity_threshold"],
                "best_similarity_score": result["best_similarity_score"],
                "threshold_met": result["threshold_met"],
                "retrieval_status": result["retrieval_status"],
                "failure_reason": result["failure_reason"],
                "retrieval_latency_seconds": result["retrieval_latency_seconds"],
                "retrieved_count": result["retrieved_count"],
                "retrieved_document_ids": ", ".join(
                    map(str, sorted({
                        chunk["document_id"]
                        for chunk in chunks
                    }))
                ),
                "retrieved_chunk_ids": ", ".join(
                    str(chunk["chunk_id"])
                    for chunk in chunks
                ),
                "retrieved_scores": ", ".join(
                    str(chunk["score"])
                    for chunk in chunks
                ),
                "response_generation_status": result["response_generation_status"],
            })

    # RETRIEVAL METRICS JSON

    metrics_json = results_dir / "retrieval_metrics.json"

    with open(metrics_json, "w", encoding="utf-8") as file:
        json.dump(
            retrieval_metrics,
            file,
            indent=2,
            ensure_ascii=False,
        )

    # RETRIEVAL METRICS CSV

    metrics_csv = results_dir / "retrieval_metrics.csv"

    with open(
        metrics_csv,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:

        case_results = retrieval_metrics.get(
            "case_results",
            [],
        )

        if case_results:

            writer = csv.DictWriter(
                file,
                fieldnames=list(case_results[0].keys()),
            )

            writer.writeheader()
            writer.writerows(case_results)

        else:

            writer = csv.writer(file)
            writer.writerow(["No case results available"])

    # ANSWER EVALUATION JSON

    answer_json = (
        results_dir / "answer_evaluation_results.json"
    )

    with open(answer_json, "w", encoding="utf-8") as file:
        json.dump(
            {
                "metadata": metadata,
                "results": answer_results,
            },
            file,
            indent=2,
            ensure_ascii=False,
        )

    # ANSWER EVALUATION CSV

    answer_csv = (
        results_dir / "answer_evaluation_results.csv"
    )

    answer_fields = [
        "id",
        "expected_behavior",
        "generated_answer",
        "judge_status",
        "judge_error",
        "correctness",
        "relevance",
        "faithfulness",
        "hallucination_score",
        "judge_pass",
        "abstention_pass",
        "citation_pass",
        "hallucination_detected",
        "overall_passed",
        "evaluation_latency_seconds",
        "evaluation_error",
    ]

    with open(
        answer_csv,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=answer_fields,
        )

        writer.writeheader()

        for result in answer_results:

            judge = result.get("judge") or {}
            abstention = result.get("abstention") or {}
            citations = result.get("citations") or {}
            hallucinations = result.get("hallucinations") or {}

            writer.writerow({
                "id": result["id"],
                "expected_behavior": result["expected_behavior"],
                "generated_answer": result.get("generated_answer"),
                "judge_status": result["judge_status"],
                "judge_error": result.get("judge_error"),
                "correctness": judge.get("correctness"),
                "relevance": judge.get("relevance"),
                "faithfulness": judge.get("faithfulness"),
                "hallucination_score": judge.get("hallucination"),
                "judge_pass": judge.get("pass"),
                "abstention_pass": abstention.get("passed"),
                "citation_pass": citations.get("passed"),
                "hallucination_detected": hallucinations.get(
                    "hallucination_detected"
                ),
                "overall_passed": result["overall_passed"],
                "evaluation_latency_seconds": result.get(
                    "evaluation_latency_seconds"
                ),
                "evaluation_error": result.get("evaluation_error"),
            })

    # ANSWER METRICS JSON

    answer_metrics_json = (
        results_dir / "answer_evaluation_metrics.json"
    )

    with open(answer_metrics_json, "w", encoding="utf-8") as file:
        json.dump(
            {
                "metadata": metadata,
                "metrics": answer_metrics,
                "latency": latency_metrics,
            },
            file,
            indent=2,
            ensure_ascii=False,
        )

    latency_json = results_dir / "evaluation_latency.json"

    with open(latency_json, "w", encoding="utf-8") as file:
        json.dump(
            latency_metrics,
            file,
            indent=2,
            ensure_ascii=False,
        )

    metadata_path = results_dir / "run_metadata.json"

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(
            metadata,
            file,
            indent=2,
            ensure_ascii=False,
        )

    markdown_report = results_dir / "evaluation_run_report.md"

    report_lines = [
        "# RAG Evaluation Run Report",
        "",
        f"- Run ID: `{metadata['run_id']}`",
        f"- Execution date: {metadata.get('execution_date', 'Not available')}",
        f"- Dataset: {metadata.get('dataset_name')}",
        f"- Dataset cases: {latency_metrics.get('total_cases', 0)}",
        "",
        "## Evaluation Latency",
        "",
        f"- Total execution time: {latency_metrics.get('total_execution_seconds', 0)} seconds",
        f"- Average time per case: {latency_metrics.get('average_seconds_per_case', 0)} seconds",
        f"- Total retrieval time: {latency_metrics.get('retrieval_time_seconds', 0)} seconds",
        f"- Total generation time: {latency_metrics.get('generation_time_seconds', 0)} seconds",
        f"- Total answer evaluation time: {latency_metrics.get('evaluation_time_seconds', 0)} seconds",
        f"- Other overhead: {latency_metrics.get('other_overhead_seconds', 0)} seconds",
        "",
        f"> Timing scope: {latency_metrics.get('timing_scope', 'Not available')}",
        "",
        "## Retrieval Metrics",
        "",
        f"- Hit Rate@{TOP_K}: {retrieval_metrics.get('hit_rate_at_k', 'Not available')}",
        f"- Precision@{TOP_K}: {retrieval_metrics.get('mean_precision_at_k', 'Not available')}",
        f"- Evidence Recall@{TOP_K}: {retrieval_metrics.get('mean_evidence_recall_at_k', 'Not available')}",
        f"- MRR@{TOP_K}: {retrieval_metrics.get('mrr_at_k', 'Not available')}",
        "",
        "## Answer Metrics",
        "",
        f"- Overall pass rate: {answer_metrics.get('overall_pass_rate', 'Not available')}",
        f"- Evaluation coverage: {answer_metrics.get('evaluation_coverage', 'Not available')}",
        f"- Abstention accuracy: {answer_metrics.get('abstention_accuracy', 'Not available')}",
        f"- Clarification accuracy: {answer_metrics.get('clarification_accuracy', 'Not available')}",
        f"- Citation pass rate: {answer_metrics.get('citation_pass_rate', 'Not available')}",
        f"- Hallucination rate: {answer_metrics.get('hallucination_rate', 'Not available')}",
        "",
    ]

    markdown_report.write_text(
        "\n".join(report_lines),
        encoding="utf-8",
    )


    print("\n" + "=" * 60)
    print("RAG RETRIEVAL AND ANSWER EVALUATION SUMMARY")
    print("=" * 60)

    print(f'Total test cases: {len(retrieval_results)}')

    print(
        "Threshold passed:",
        sum(
            result["threshold_met"]
            for result in retrieval_results
        ),
    )

    print(
        "Threshold failed:",
        sum(
            not result["threshold_met"]
            for result in retrieval_results
        ),
    )

    print(
        f"\nHit Rate@{TOP_K}: "
        f'{retrieval_metrics.get("hit_rate_at_k", "Not available")}'
    )

    print(
        f"Precision@{TOP_K}: "
        f'{retrieval_metrics.get("mean_precision_at_k", "Not available")}'
    )

    print(
        f"Evidence Recall@{TOP_K}: "
        f'{retrieval_metrics.get("mean_evidence_recall_at_k", "Not available")}'
    )

    print(
        f"MRR@{TOP_K}: "
        f'{retrieval_metrics.get("mrr_at_k", "Not available")}'
    )

    print("\nANSWER EVALUATION")

    print(
        f'Overall pass rate: '
        f'{answer_metrics.get("overall_pass_rate", "Not available")}'
    )

    print(
        f'Evaluation coverage: '
        f'{answer_metrics.get("evaluation_coverage", "Not available")}'
    )

    print(
        f'Quality-evaluated cases: '
        f'{answer_metrics.get("quality_evaluated_cases", "Not available")}'
    )

    print(
        f'Infrastructure failures: '
        f'{answer_metrics.get("infrastructure_failure_count", 0)}'
    )

    print(
        f'Abstention accuracy: '
        f'{answer_metrics.get("abstention_accuracy", "Not available")}'
    )

    print(
        f'Clarification accuracy: '
        f'{answer_metrics.get("clarification_accuracy", "Not available")}'
    )

    print(
        f'Citation pass rate: '
        f'{answer_metrics.get("citation_pass_rate", "Not available")}'
    )

    print(
        f'Hallucination rate: '
        f'{answer_metrics.get("hallucination_rate", "Not available")}'
    )

    print(
        f'Judge errors: '
        f'{answer_metrics.get("judge_error_count", 0)}'
    )

    print(
        f'Generation failures: '
        f'{answer_metrics.get("generation_failure_count", 0)}'
    )

    print(
        f'Evaluation failures: '
        f'{answer_metrics.get("evaluation_failure_count", 0)}'
    )

    print("\nSaved files:")

    for path in (
        validation_json,
        retrieval_json,
        retrieval_csv,
        metrics_json,
        metrics_csv,
        answer_json,
        answer_csv,
        answer_metrics_json,
        latency_json,
        markdown_report,
        metadata_path,
    ):

        print(path)

    print("=" * 60)

if __name__ == "__main__":

    evaluation = run_evaluation()
    save_results(evaluation)
