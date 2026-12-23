import csv
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.database.connection import get_connection
from app.services.retriever import retrieve_relevant_chunks

DATASET = ROOT / "evaluation" / "datasets" / "rag_golden_dataset_v1.json"
OUTPUT = ROOT / "evaluation" / "results" / "retrieval_latency_results"

WARMUP_RUNS = 3
MEASURED_RUNS = 5
TOP_K_VALUES = [3, 5, 8]
THRESHOLD = 0.40

def main():
    cases = json.loads(DATASET.read_text(encoding="utf-8-sig"))["test_cases"]
    questions = [case["question"] for case in cases]

    db = get_connection()
    records = []

    try:
        for top_k in TOP_K_VALUES:
            print(f"\nBenchmarking K={top_k}...")

            # Warm up model and retrieval components; exclude these timings.
            for question in questions[:WARMUP_RUNS]:
                retrieve_relevant_chunks(
                    db, question, top_k=top_k, threshold=THRESHOLD
                )

            timings = []

            for case in cases:
                question = case["question"]
                run_times = []

                for _ in range(MEASURED_RUNS):
                    start = time.perf_counter()
                    retrieve_relevant_chunks(
                        db, question, top_k=top_k, threshold=THRESHOLD
                    )
                    run_times.append((time.perf_counter() - start) * 1000)

                latency = statistics.mean(run_times)
                timings.append(latency)

                records.append({
                    "case_id": case["id"],
                    "expected_behavior": case["expected_behavior"],
                    "top_k": top_k,
                    "mean_latency_ms": round(latency, 3),
                    "median_latency_ms": round(statistics.median(run_times), 3),
                    "measured_runs": MEASURED_RUNS,
                })

            print(
                f"K={top_k}: mean={statistics.mean(timings):.3f} ms, "
                f"median={statistics.median(timings):.3f} ms"
            )

    finally:
        db.close()

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT.with_suffix(".json").open("w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)

    with OUTPUT.with_suffix(".csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

    print("\nSaved:")
    print(OUTPUT.with_suffix(".json"))
    print(OUTPUT.with_suffix(".csv"))

if __name__ == "__main__":
    main()

