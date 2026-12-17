
import sys
import json
import csv
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"

sys.path.insert(0, str(BACKEND_DIR))

from app.database.connection import get_connection
from app.services.retriever import retrieve_relevant_chunks


# Evaluation configuration
DATASET_PATH = (
    PROJECT_ROOT
    / "evaluation"
    / "datasets"
    / "rag_golden_dataset_v1.json"
)

RESULTS_DIR = (
    PROJECT_ROOT
    / "evaluation"
    / "results"
    / "top_k_3"
)

ALLOWED_DOCUMENT_IDS = {10, 11, 12, 13, 14}

TOP_K = 3
SIMILARITY_THRESHOLD = 0.40

# Search the existing index, then restrict results to approved documents.
SEARCH_LIMIT = 113


def run_evaluation():

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    test_cases = dataset["test_cases"]
    results = []

    db = get_connection()

    try:
        for case in test_cases:

            question = case["question"]

            # Retrieve candidates without filtering out low scores.
            chunks = retrieve_relevant_chunks(
                db,
                question,
                top_k=SEARCH_LIMIT,
                threshold=SIMILARITY_THRESHOLD
            )

            # Keep only approved evaluation documents.
            candidates = [
                chunk for chunk in chunks
                if chunk["document_id"] in ALLOWED_DOCUMENT_IDS
            ]

            # Highest-scoring candidates, including those below threshold.
            candidates.sort(
                key=lambda chunk: chunk["score"],
                reverse=True
            )

            top_candidates = candidates[:TOP_K]

            # Only chunks passing the threshold count as retrieved.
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

            result = {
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

                "retrieved_count": len(retrieved_chunks),

                "response_generation_status": (
                    "Not executed - retrieval-only evaluation"
                ),

                "top_candidates": top_candidates,
                "retrieved_chunks": retrieved_chunks
            }

            results.append(result)

            print(
                f'{case["id"]} | '
                f'Best score: {best_score} | '
                f'Status: {retrieval_status} | '
                f'Retrieved: {len(retrieved_chunks)}'
            )

    finally:
        db.close()

    return results


def save_results(results):

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Save detailed JSON
    json_path = RESULTS_DIR / "retrieval_results.json"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)

    # Save CSV
    csv_path = RESULTS_DIR / "retrieval_results.csv"

    fields = [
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
        "retrieved_count",
        "retrieved_document_ids",
        "retrieved_chunk_ids",
        "retrieved_scores",
        "response_generation_status"
    ]

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for result in results:

            chunks = result["retrieved_chunks"]

            document_ids = sorted({
                chunk["document_id"] for chunk in chunks
            })

            chunk_ids = [
                chunk["chunk_id"] for chunk in chunks
            ]

            scores = [
                chunk["score"] for chunk in chunks
            ]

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
                "retrieved_count": result["retrieved_count"],
                "retrieved_document_ids": ", ".join(
                    map(str, document_ids)
                ),
                "retrieved_chunk_ids": ", ".join(
                    map(str, chunk_ids)
                ),
                "retrieved_scores": ", ".join(
                    map(str, scores)
                ),
                "response_generation_status":
                    result["response_generation_status"]
            })

    print("\nEvaluation completed.")
    print(f"Total test cases: {len(results)}")
    print(f"JSON saved: {json_path}")
    print(f"CSV saved: {csv_path}")


if __name__ == "__main__":

    results = run_evaluation()
    save_results(results)
