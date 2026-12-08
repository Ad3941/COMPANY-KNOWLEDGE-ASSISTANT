
import sqlite3

from pathlib import Path

from app.database.connection import get_connection
from app.services.embeddings import generate_query_embedding
from app.services.vector_store import search_vectors


TOP_K = 5
THRESHOLD = 0.40

QUESTIONS = [
    "What are the core working hours for office employees?",
    "What is the procedure if I want to take a vacation?",
    "Am I allowed to work from home during the week?",
    "How do I get reimbursed for client travel costs?",
    "What are both the notice period requirements during probation and after confirmation?",
    "What hardware is issued during onboarding and what is the policy if it gets damaged?",
]


def main():
    db = get_connection()

    try:
        for number, question in enumerate(QUESTIONS, start=1):
            print("\n" + "=" * 90)
            print(f"QUESTION {number}: {question}")
            print("=" * 90)

            embedding = generate_query_embedding(question)
            matches = search_vectors(embedding, top_k=TOP_K)

            if not matches:
                print("No matching vectors found.")
                continue

            for rank, match in enumerate(matches, start=1):
                chunk_id = match["faiss_id"]
                score = match["score"]

                row = db.execute(
                    """
                    SELECT
                        dc.id,
                        dc.content,
                        dc.page_number,
                        d.filename,
                        d.status
                    FROM document_chunks dc
                    JOIN documents d ON d.id = dc.document_id
                    WHERE dc.id = ?
                    """,
                    (chunk_id,),
                ).fetchone()

                if not row:
                    print(f"\nRank {rank}: Chunk {chunk_id} not found in SQLite.")
                    continue

                status = "PASS" if score >= THRESHOLD else "FILTERED"

                print(f"\nRank: {rank}")
                print(f"Document: {row['filename']}")
                print(f"Page: {row['page_number']}")
                print(f"Status: {row['status']}")
                print(f"Similarity: {score:.4f}")
                print(f"Threshold: {THRESHOLD:.2f}")
                print(f"Result: {status}")
                print("-" * 70)
                print(row["content"][:700])

    finally:
        db.close()


if __name__ == "__main__":
    main()
