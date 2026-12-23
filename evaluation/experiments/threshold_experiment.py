import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.database.connection import get_connection
from app.services.retriever import retrieve_relevant_chunks
from evaluation.evaluators.retrieval_evaluator import evaluate_retrieval

DATASET_PATH = ROOT / "evaluation/datasets/rag_golden_dataset_v1.json"
OUTPUT_DIR = ROOT / "evaluation/results"
REPORT_PATH = ROOT / "evaluation/reports/experiment_1_threshold_comparison.md"

THRESHOLDS = [0.35, 0.40, 0.45]
K = 5
SEARCH_LIMIT = 113
ALLOWED_DOCUMENT_IDS = {10, 11, 12, 13, 14}


def load_cases():
    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    cases = dataset["test_cases"]
    if len(cases) < 40:
        raise ValueError(f"Expected at least 40 cases; found {len(cases)}.")

    return cases


def metric_summary(results):
    return {
        "hit_rate_at_k": results["hit_rate_at_k"],
        "mean_precision_at_k": results["mean_precision_at_k"],
        "mean_evidence_recall_at_k": results["mean_evidence_recall_at_k"],
        "mrr_at_k": results["mrr_at_k"],
    }


def evaluate_configuration(db, cases, threshold):
    raw_results = []
    gated_results = []
    latencies = []
    answerable_count = 0
    answerable_coverage_count = 0
    all_case_coverage_count = 0
    per_case = []

    for case in cases:
        question = case["question"]
        start = time.perf_counter()

        chunks = retrieve_relevant_chunks(
            db,
            question,
            top_k=SEARCH_LIMIT,
            threshold=threshold,
        )

        latency_ms = (time.perf_counter() - start) * 1000
        latencies.append(latency_ms)

        candidates = [
            chunk for chunk in chunks
            if chunk.get("document_id") in ALLOWED_DOCUMENT_IDS
        ]
        candidates.sort(
            key=lambda chunk: chunk.get("score", 0),
            reverse=True,
        )

        raw_top = candidates[:K]
        gated_top = [
            chunk for chunk in candidates
            if chunk.get(
                "passed_threshold",
                chunk.get("score", 0) >= threshold,
            )
        ][:K]

        raw_results.append({
            "id": case["id"],
            "all_candidates": raw_top,
        })
        gated_results.append({
            "id": case["id"],
            "all_candidates": gated_top,
        })

        has_gated_context = bool(gated_top)
        if has_gated_context:
            all_case_coverage_count += 1

        is_answerable = case.get("expected_behavior") == "answer"
        if is_answerable:
            answerable_count += 1
            if has_gated_context:
                answerable_coverage_count += 1

        per_case.append({
            "id": case["id"],
            "expected_behavior": case.get("expected_behavior"),
            "candidate_count": len(candidates),
            "raw_top_k_count": len(raw_top),
            "threshold_passed_count": len(gated_top),
            "best_similarity_score": (
                candidates[0].get("score") if candidates else None
            ),
            "latency_ms": round(latency_ms, 3),
        })

    raw_metrics = metric_summary(
        evaluate_retrieval(cases, raw_results, k=K)
    )
    gated_metrics = metric_summary(
        evaluate_retrieval(cases, gated_results, k=K)
    )

    return {
        "threshold": threshold,
        "k": K,
        "raw_ranking_metrics": raw_metrics,
        "threshold_gated_metrics": gated_metrics,
        "coverage": {
            "answerable_cases": answerable_count,
            "answerable_cases_with_context": answerable_coverage_count,
            "answerable_coverage": (
                answerable_coverage_count / answerable_count
                if answerable_count else 0
            ),
            "all_cases": len(cases),
            "all_cases_with_context": all_case_coverage_count,
            "all_case_coverage": all_case_coverage_count / len(cases),
        },
        "latency_ms": {
            "mean": sum(latencies) / len(latencies) if latencies else 0,
            "median": sorted(latencies)[len(latencies) // 2]
            if latencies else 0,
        },
        "per_case": per_case,
    }


def write_outputs(results, cases):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "experiment": "Similarity threshold comparison",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": str(DATASET_PATH.relative_to(ROOT)),
        "dataset_case_count": len(cases),
        "answerable_case_count": sum(
            case.get("expected_behavior") == "answer" for case in cases
        ),
        "approved_document_ids": sorted(ALLOWED_DOCUMENT_IDS),
        "top_k": K,
        "search_limit": SEARCH_LIMIT,
        "thresholds": THRESHOLDS,
        "methodology": {
            "raw_ranking": (
                "Top-K approved-document candidates before threshold gating."
            ),
            "threshold_gated": (
                "Top-K approved-document candidates marked as passing "
                "the configured similarity threshold."
            ),
            "production_configuration_changed": False,
            "answer_generation_used": False,
        },
        "results": results,
    }

    json_path = OUTPUT_DIR / "threshold_comparison.json"
    with json_path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2, ensure_ascii=False, default=str)

    csv_path = OUTPUT_DIR / "threshold_comparison.csv"
    columns = [
        "threshold",
        "hit_rate_at_5",
        "precision_at_5",
        "evidence_recall_at_5",
        "mrr_at_5",
        "gated_hit_rate_at_5",
        "gated_precision_at_5",
        "gated_evidence_recall_at_5",
        "gated_mrr_at_5",
        "answerable_coverage",
        "all_case_coverage",
        "mean_latency_ms",
        "median_latency_ms",
    ]

    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()

        for result in results:
            raw = result["raw_ranking_metrics"]
            gated = result["threshold_gated_metrics"]
            coverage = result["coverage"]
            latency = result["latency_ms"]

            writer.writerow({
                "threshold": result["threshold"],
                "hit_rate_at_5": raw["hit_rate_at_k"],
                "precision_at_5": raw["mean_precision_at_k"],
                "evidence_recall_at_5": raw["mean_evidence_recall_at_k"],
                "mrr_at_5": raw["mrr_at_k"],
                "gated_hit_rate_at_5": gated["hit_rate_at_k"],
                "gated_precision_at_5": gated["mean_precision_at_k"],
                "gated_evidence_recall_at_5": gated["mean_evidence_recall_at_k"],
                "gated_mrr_at_5": gated["mrr_at_k"],
                "answerable_coverage": coverage["answerable_coverage"],
                "all_case_coverage": coverage["all_case_coverage"],
                "mean_latency_ms": latency["mean"],
                "median_latency_ms": latency["median"],
            })

    baseline = next(r for r in results if r["threshold"] == 0.40)

    lines = [
        "# Experiment 1 — Similarity Threshold Comparison",
        "",
        f"- Generated: {payload['generated_at_utc']}",
        f"- Dataset cases: {len(cases)}",
        f"- Answerable cases: {payload['answerable_case_count']}",
        f"- Top-K: {K}",
        f"- Thresholds: {', '.join(map(str, THRESHOLDS))}",
        "- Approved documents: 10, 11, 12, 13, 14",
        "- Answer generation: not used",
        "- Production configuration: unchanged",
        "",
        "## Results",
        "",
        "| Threshold | Raw Hit Rate | Raw Precision | Raw Recall | Raw MRR | Gated Hit Rate | Gated Precision | Gated Recall | Gated MRR | Answerable Coverage | Mean Latency (ms) |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for result in results:
        raw = result["raw_ranking_metrics"]
        gated = result["threshold_gated_metrics"]
        coverage = result["coverage"]
        latency = result["latency_ms"]

        lines.append(
            f"| {result['threshold']:.2f} "
            f"| {raw['hit_rate_at_k']:.4f} "
            f"| {raw['mean_precision_at_k']:.4f} "
            f"| {raw['mean_evidence_recall_at_k']:.4f} "
            f"| {raw['mrr_at_k']:.4f} "
            f"| {gated['hit_rate_at_k']:.4f} "
            f"| {gated['mean_precision_at_k']:.4f} "
            f"| {gated['mean_evidence_recall_at_k']:.4f} "
            f"| {gated['mrr_at_k']:.4f} "
            f"| {coverage['answerable_coverage']:.4f} "
            f"| {latency['mean']:.3f} |"
        )

    lines += [
        "",
        "## Comparison with baseline threshold 0.40",
        "",
    ]

    for result in results:
        if result["threshold"] == 0.40:
            continue

        gated = result["threshold_gated_metrics"]
        baseline_gated = baseline["threshold_gated_metrics"]

        lines.append(f"### Threshold {result['threshold']:.2f}")
        for key, label in [
            ("hit_rate_at_k", "Gated Hit Rate"),
            ("mean_precision_at_k", "Gated Precision"),
            ("mean_evidence_recall_at_k", "Gated Evidence Recall"),
            ("mrr_at_k", "Gated MRR"),
        ]:
            delta = gated[key] - baseline_gated[key]
            lines.append(f"- {label} change versus 0.40: {delta:+.4f}")

        coverage_delta = (
            result["coverage"]["answerable_coverage"]
            - baseline["coverage"]["answerable_coverage"]
        )
        lines.append(
            f"- Answerable coverage change versus 0.40: {coverage_delta:+.4f}"
        )
        lines.append("")

    lines += [
        "## Interpretation",
        "",
        "- Raw ranking metrics should remain the same across thresholds "
        "when the underlying candidate ranking is unchanged.",
        "- Threshold-gated metrics and coverage show the effect of filtering "
        "evidence before answer generation.",
        "- Latency is retrieval-only and excludes answer generation.",
        "- Select a threshold only after considering evidence quality "
        "alongside answerable-case coverage.",
        "",
        "## Limitations",
        "",
        "- This experiment evaluates retrieval, not generated answer quality.",
        "- It does not establish that a higher threshold reduces hallucinations.",
        "- Results apply to this dataset, approved documents, and current index.",
        "",
    ]

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")

    print("\nEXPERIMENT COMPLETED")
    print(f"JSON:   {json_path}")
    print(f"CSV:    {csv_path}")
    print(f"REPORT: {REPORT_PATH}")


def main():
    cases = load_cases()
    db = get_connection()

    try:
        results = [
            evaluate_configuration(db, cases, threshold)
            for threshold in THRESHOLDS
        ]
    finally:
        close = getattr(db, "close", None)
        if callable(close):
            close()

    write_outputs(results, cases)


if __name__ == "__main__":
    main()
