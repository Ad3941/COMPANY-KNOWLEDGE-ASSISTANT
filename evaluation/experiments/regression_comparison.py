import csv
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]

RUNS = {
    "baseline": "f8bb505e-5c2a-447f-b487-9db6f699bafe",
    "latest": "f0fd91b4-97ff-4e0d-8237-ebe1235f5c18",
}

RUN_ROOT = ROOT / "evaluation/results/integrated_answer_run"
OUTPUT_DIR = ROOT / "evaluation/results"
REPORT_DIR = ROOT / "evaluation/reports"

JSON_OUT = OUTPUT_DIR / "regression_comparison.json"
CSV_OUT = OUTPUT_DIR / "regression_comparison.csv"
MD_OUT = REPORT_DIR / "regression_comparison.md"


def load_json(path):
    if not path.exists():
        raise FileNotFoundError(f"Required evaluation file missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def load_run(run_id):
    folder = RUN_ROOT / run_id

    answers = load_json(folder / "answer_evaluation_results.json")
    metrics = load_json(folder / "answer_evaluation_metrics.json")
    retrieval = load_json(folder / "retrieval_metrics.json")

    answer_records = {
        item["id"]: item for item in answers["results"]
    }
    retrieval_records = {
        item["id"]: item for item in retrieval["case_results"]
    }

    return {
        "folder": folder,
        "answers": answers,
        "metrics": metrics["metrics"],
        "metadata": answers["metadata"],
        "answer_records": answer_records,
        "retrieval": retrieval,
        "retrieval_records": retrieval_records,
    }


def compare_case(case_id, baseline, latest):
    old = baseline["answer_records"][case_id]
    new = latest["answer_records"][case_id]

    old_pass = bool(old.get("overall_passed"))
    new_pass = bool(new.get("overall_passed"))

    old_citation = old.get("citations", {}).get("passed")
    new_citation = new.get("citations", {}).get("passed")

    old_hallucination = old.get("hallucinations", {}).get(
        "hallucination_detected"
    )
    new_hallucination = new.get("hallucinations", {}).get(
        "hallucination_detected"
    )

    old_retrieval = baseline["retrieval_records"].get(case_id, {})
    new_retrieval = latest["retrieval_records"].get(case_id, {})

    if old_pass and not new_pass:
        status = "REGRESSION"
    elif not old_pass and new_pass:
        status = "IMPROVEMENT"
    elif old_pass and new_pass:
        status = "PASS_STABLE"
    else:
        status = "FAIL_STABLE"

    old_judge = old.get("judge", {})
    new_judge = new.get("judge", {})

    score_decreased = any(
        old_judge.get(key) is not None
        and new_judge.get(key) is not None
        and new_judge[key] < old_judge[key]
        for key in ("correctness", "relevance", "faithfulness")
    )

    same_retrieval = (
        old_retrieval.get("hit") == new_retrieval.get("hit")
        and old_retrieval.get("evidence_recall_at_k")
        == new_retrieval.get("evidence_recall_at_k")
    )

    if (
        status == "REGRESSION"
        and old_citation is True and new_citation is True
        and old_hallucination is False
        and new_hallucination is False
        and same_retrieval
        and old_judge.get("faithfulness") == new_judge.get("faithfulness")
        and score_decreased
    ):
        regression_type = "JUDGE_SCORE_ONLY_REVIEW"
    elif status == "REGRESSION":
        regression_type = "PASS_TO_FAIL_REQUIRES_REVIEW"
    elif status == "IMPROVEMENT":
        regression_type = "FAIL_TO_PASS"
    else:
        regression_type = "NO_PASS_STATUS_CHANGE"

    return {
        "id": case_id,
        "status": status,
        "regression_type": regression_type,
        "baseline_passed": old_pass,
        "latest_passed": new_pass,
        "baseline_failure_type": old.get("failure_type"),
        "latest_failure_type": new.get("failure_type"),
        "baseline_citation_passed": old_citation,
        "latest_citation_passed": new_citation,
        "citation_regression": (
            old_citation is True and new_citation is False
        ),
        "citation_improvement": (
            old_citation is False and new_citation is True
        ),
        "baseline_hallucination": old_hallucination,
        "latest_hallucination": new_hallucination,
        "new_hallucination": (
            old_hallucination is False and new_hallucination is True
        ),
        "baseline_correctness": old.get("judge", {}).get("correctness"),
        "latest_correctness": new.get("judge", {}).get("correctness"),
        "baseline_relevance": old.get("judge", {}).get("relevance"),
        "latest_relevance": new.get("judge", {}).get("relevance"),
        "baseline_faithfulness": old.get("judge", {}).get("faithfulness"),
        "latest_faithfulness": new.get("judge", {}).get("faithfulness"),
        "answer_changed": (
            old.get("generated_answer") != new.get("generated_answer")
        ),
        "baseline_retrieval_hit": old_retrieval.get("hit"),
        "latest_retrieval_hit": new_retrieval.get("hit"),
        "retrieval_hit_regression": (
            old_retrieval.get("hit") is True
            and new_retrieval.get("hit") is False
        ),
        "baseline_evidence_recall": old_retrieval.get(
            "evidence_recall_at_k"
        ),
        "latest_evidence_recall": new_retrieval.get(
            "evidence_recall_at_k"
        ),
    }


def metric_delta(old, new, key):
    return round(new.get(key, 0) - old.get(key, 0), 6)


def main():
    baseline = load_run(RUNS["baseline"])
    latest = load_run(RUNS["latest"])

    baseline_ids = set(baseline["answer_records"])
    latest_ids = set(latest["answer_records"])

    if baseline_ids != latest_ids:
        raise ValueError(
            "Run case IDs do not match. "
            f"Missing latest: {sorted(baseline_ids - latest_ids)}; "
            f"Missing baseline: {sorted(latest_ids - baseline_ids)}"
        )

    if set(baseline["retrieval_records"]) != set(latest["retrieval_records"]):
        raise ValueError("Retrieval case IDs do not match between runs.")

    case_ids = sorted(baseline_ids)

    comparisons = [
        compare_case(case_id, baseline, latest)
        for case_id in case_ids
    ]

    regressions = [
        item for item in comparisons if item["status"] == "REGRESSION"
    ]
    improvements = [
        item for item in comparisons if item["status"] == "IMPROVEMENT"
    ]
    citation_regressions = [
        item for item in comparisons if item["citation_regression"]
    ]
    new_hallucinations = [
        item for item in comparisons if item["new_hallucination"]
    ]
    retrieval_regressions = [
        item for item in comparisons if item["retrieval_hit_regression"]
    ]

    old_metrics = baseline["metrics"]
    new_metrics = latest["metrics"]

    metric_keys = [
        "overall_pass_rate",
        "abstention_accuracy",
        "clarification_accuracy",
        "citation_pass_rate",
        "hallucination_rate",
        "evaluation_coverage",
    ]

    metric_comparison = {
        key: {
            "baseline": old_metrics.get(key),
            "latest": new_metrics.get(key),
            "change": metric_delta(old_metrics, new_metrics, key),
        }
        for key in metric_keys
    }

    score_comparison = {}
    for key in ["correctness", "relevance", "faithfulness", "hallucination"]:
        old_value = old_metrics.get("judge_average_scores", {}).get(key)
        new_value = new_metrics.get("judge_average_scores", {}).get(key)

        score_comparison[key] = {
            "baseline": old_value,
            "latest": new_value,
            "change": (
                round(new_value - old_value, 6)
                if old_value is not None and new_value is not None
                else None
            ),
        }

    report_data = {
        "report": "Baseline versus latest RAG regression comparison",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "baseline_run_id": RUNS["baseline"],
        "latest_run_id": RUNS["latest"],
        "case_count": len(case_ids),
        "configuration": {
            "baseline": baseline["metadata"],
            "latest": latest["metadata"],
        },
        "aggregate_metrics": metric_comparison,
        "judge_average_scores": score_comparison,
        "case_summary": {
            "regression_count": len(regressions),
            "improvement_count": len(improvements),
            "stable_pass_count": sum(
                x["status"] == "PASS_STABLE" for x in comparisons
            ),
            "stable_fail_count": sum(
                x["status"] == "FAIL_STABLE" for x in comparisons
            ),
            "citation_regression_count": len(citation_regressions),
            "new_hallucination_count": len(new_hallucinations),
            "retrieval_hit_regression_count": len(retrieval_regressions),
        },
        "regressions": regressions,
        "improvements": improvements,
        "citation_regressions": citation_regressions,
        "new_hallucinations": new_hallucinations,
        "retrieval_regressions": retrieval_regressions,
        "all_case_comparisons": comparisons,
        "infrastructure": {
            "baseline_failures": old_metrics.get(
                "infrastructure_failure_count"
            ),
            "latest_failures": new_metrics.get(
                "infrastructure_failure_count"
            ),
            "baseline_generation_failures": old_metrics.get(
                "generation_failure_count"
            ),
            "latest_generation_failures": new_metrics.get(
                "generation_failure_count"
            ),
            "baseline_evaluation_failures": old_metrics.get(
                "evaluation_failure_count"
            ),
            "latest_evaluation_failures": new_metrics.get(
                "evaluation_failure_count"
            ),
        },
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    JSON_OUT.write_text(
        json.dumps(report_data, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )

    csv_fields = list(comparisons[0].keys())
    with CSV_OUT.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=csv_fields)
        writer.writeheader()
        writer.writerows(comparisons)

    lines = [
        "# Regression Comparison Report",
        "",
        f"- Generated: {report_data['generated_at_utc']}",
        f"- Baseline run: `{RUNS['baseline']}`",
        f"- Latest run: `{RUNS['latest']}`",
        f"- Cases compared: {len(case_ids)}",
        "",
        "## Aggregate metric comparison",
        "",
        "| Metric | Baseline | Latest | Change |",
        "|---|---:|---:|---:|",
    ]

    labels = {
        "overall_pass_rate": "Overall answer pass rate",
        "abstention_accuracy": "Abstention accuracy",
        "clarification_accuracy": "Clarification accuracy",
        "citation_pass_rate": "Citation pass rate",
        "hallucination_rate": "Hallucination rate",
        "evaluation_coverage": "Evaluation coverage",
    }

    for key, values in metric_comparison.items():
        lines.append(
            f"| {labels[key]} "
            f"| {values['baseline']} "
            f"| {values['latest']} "
            f"| {values['change']:+.4f} |"
        )

    lines += [
        "",
        "## Judge average scores",
        "",
        "| Score | Baseline | Latest | Change |",
        "|---|---:|---:|---:|",
    ]

    for key, values in score_comparison.items():
        lines.append(
            f"| {key.title()} | {values['baseline']} "
            f"| {values['latest']} | {values['change']:+.4f} |"
        )

    summary = report_data["case_summary"]

    lines += [
        "",
        "## Case-level comparison",
        "",
        f"- Regressions: **{summary['regression_count']}**",
        f"- Improvements: **{summary['improvement_count']}**",
        f"- Stable passing cases: {summary['stable_pass_count']}",
        f"- Stable failing cases: {summary['stable_fail_count']}",
        f"- Citation regressions: {summary['citation_regression_count']}",
        f"- New hallucinations: {summary['new_hallucination_count']}",
        f"- Retrieval hit regressions: {summary['retrieval_hit_regression_count']}",
        "",
        "### Regressed cases",
        "",
    ]
    if regressions:
        for item in regressions:
            lines.append(
                f"- **{item['id']}** — "
                f"classification: `{item['regression_type']}`; "
                f"baseline failure type: {item['baseline_failure_type']}; "
                f"latest failure type: {item['latest_failure_type']}."
            )

            if item["regression_type"] == "JUDGE_SCORE_ONLY_REVIEW":
                lines.append(
                    "  - Judge-score review: correctness/relevance scores "
                    "decreased, while retrieval, citation validity, and "
                    "faithfulness remained unchanged. Human review required."
                )
            elif item["regression_type"] == "PASS_TO_FAIL_REQUIRES_REVIEW":
                lines.append(
                    "  - A previously passing case failed. Investigate "
                    "the answer and supporting evidence."
                )
    else:
        lines.append("- No case-level pass-to-fail regressions detected.")
    if improvements:
        for item in improvements:
            lines.append(f"- **{item['id']}** — changed from fail to pass.")
    else:
        lines.append("- No case-level fail-to-pass improvements detected.")

    lines += [
        "",
        "### Citation regressions",
        "",
    ]

    if citation_regressions:
        lines.extend(f"- **{x['id']}**" for x in citation_regressions)
    else:
        lines.append("- No new citation regressions detected.")

    lines += ["", "### New hallucinations", ""]

    if new_hallucinations:
        lines.extend(f"- **{x['id']}**" for x in new_hallucinations)
    else:
        lines.append("- No new hallucinations detected by the stored evaluator.")

    lines += [
        "",
        "### Retrieval hit regressions",
        "",
    ]

    if retrieval_regressions:
        lines.extend(f"- **{x['id']}**" for x in retrieval_regressions)
    else:
        lines.append("- No retrieval hit regressions detected.")

    infra = report_data["infrastructure"]
    lines += [
        "",
        "## Infrastructure and execution checks",
        "",
        f"- Infrastructure failures: {infra['baseline_failures']} → {infra['latest_failures']}",
        f"- Generation failures: {infra['baseline_generation_failures']} → {infra['latest_generation_failures']}",
        f"- Evaluation failures: {infra['baseline_evaluation_failures']} → {infra['latest_evaluation_failures']}",
        "",
        "## Configuration consistency",
        "",
    ]

    config_keys = [
        "embedding_model",
        "llm_model",
        "top_k",
        "similarity_threshold",
        "search_limit",
        "allowed_document_ids",
        "dataset_version",
    ]

    config_differences = []
    for key in config_keys:
        old_value = baseline["metadata"].get(key)
        new_value = latest["metadata"].get(key)
        same = old_value == new_value
        lines.append(
            f"- {key}: `{old_value}` → `{new_value}` "
            f"({'unchanged' if same else 'CHANGED'})"
        )
        if not same:
            config_differences.append(key)

    lines += [
        "",
        "## Overall assessment",
        "",
    ]

    if regressions or citation_regressions or new_hallucinations:
        lines.append(
            "**Regression detected:** review the affected case IDs before "
            "accepting the latest run."
        )
    elif config_differences:
        lines.append(
            "**Configuration changed:** interpret metric differences "
            "as a configuration comparison, not a like-for-like regression."
        )
    else:
        lines.append(
            "**No case-level pass, citation, or hallucination regression "
            "detected in the compared records.**"
        )

    lines += [
        "",
        "## Limitations",
        "",
        "- This report compares the stored evaluator outputs; it does not "
        "independently verify the judge's decisions.",
        "- A zero measured hallucination rate does not prove that the system "
        "cannot hallucinate.",
        "- Changes in generated wording are recorded but are not automatically "
        "classified as regressions.",
        "- Human review is still required for important company decisions.",
        "",
    ]

    MD_OUT.write_text("\n".join(lines), encoding="utf-8")

    print("\nREGRESSION COMPARISON COMPLETED")
    print(f"Cases compared: {len(case_ids)}")
    print(f"Regressions: {len(regressions)}")
    print(f"Improvements: {len(improvements)}")
    print(f"Citation regressions: {len(citation_regressions)}")
    print(f"New hallucinations: {len(new_hallucinations)}")
    print(f"Retrieval hit regressions: {len(retrieval_regressions)}")
    print(f"\nJSON:   {JSON_OUT}")
    print(f"CSV:    {CSV_OUT}")
    print(f"REPORT: {MD_OUT}")


if __name__ == "__main__":
    main()
