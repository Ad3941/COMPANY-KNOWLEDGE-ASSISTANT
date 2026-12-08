import sqlite3

from app.database.models import Document
from app.database.repository import update_chunks_faiss_and_document_status
from app.services.embeddings import generate_embeddings
from app.services.vector_store import add_vectors, remove_vectors


def index_document_chunks(
    db: sqlite3.Connection,
    document: Document,
    chunks: list,
) -> int:
    """Embed saved chunks and index them in FAISS."""

    if not chunks:
        raise ValueError("No document chunks available for indexing.")

    vector_ids = [chunk.id for chunk in chunks]

    if any(vector_id is None for vector_id in vector_ids):
        raise ValueError("Every chunk must be saved before indexing.")

    vectors_added = False

    try:
        embeddings = generate_embeddings(
            [chunk.content for chunk in chunks]
        )

        add_vectors(embeddings, vector_ids)
        vectors_added = True

        update_chunks_faiss_and_document_status(
            db=db,
            document=document,
            chunks=chunks,
            status="indexed",
        )

        return len(chunks)

    except Exception:
        db.rollback()

        # Remove vectors only if this operation successfully added them.
        if vectors_added:
            remove_vectors(vector_ids)

        raise