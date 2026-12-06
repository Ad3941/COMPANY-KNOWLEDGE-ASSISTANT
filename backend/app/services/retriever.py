
from sqlalchemy.orm import Session

from app.database.models import Document, DocumentChunk
from app.services.embeddings import generate_query_embedding
from app.services.vector_store import search_vectors


TOP_K = 3
SIMILARITY_THRESHOLD = 0.40


def retrieve_relevant_chunks(
    db: Session,
    question: str,
    top_k: int = TOP_K,
    threshold: float = SIMILARITY_THRESHOLD,
) -> list[dict]:
    """Retrieve relevant document chunks using FAISS."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    if not 0.0 <= threshold <= 1.0:
        raise ValueError("Threshold must be between 0 and 1.")

    query_embedding = generate_query_embedding(question)

    matches = search_vectors(query_embedding, top_k=top_k)

    if not matches:
        return []

    results = []

    for match in matches:
        passed_threshold = match["score"] >= threshold

        chunk = (
            db.query(DocumentChunk)
            .filter(DocumentChunk.id == match["faiss_id"])
            .first()
        )

        if not chunk:
            continue

        document = (
            db.query(Document)
            .filter(Document.id == chunk.document_id)
            .first()
        )

        if not document or document.status != "indexed":
            continue

        results.append({
            "chunk_id": chunk.id,
            "document_id": document.id,
            "document_name": document.filename,
            "page_number": chunk.page_number,
            "content": chunk.content,
            "score": round(match["score"], 4),
            "threshold": threshold,
            "passed_threshold": passed_threshold,
        })

    return results
