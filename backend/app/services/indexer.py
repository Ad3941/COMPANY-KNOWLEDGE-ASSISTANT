
import sqlite3

import numpy as np

from app.database.models import Document
from app.database.repository import update_chunks_faiss_and_document_status
from app.services.embeddings import generate_embeddings
from app.services.vector_store import (
    DIMENSION,
    add_vectors,
    rebuild_index,
    remove_vectors,
)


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

        if vectors_added:
            try:
                remove_vectors(vector_ids)
            except Exception as cleanup_error:
                raise RuntimeError(
                    "Indexing failed and FAISS cleanup also failed. "
                    "FAISS consistency recovery is required."
                ) from cleanup_error

        raise


def rebuild_faiss_from_database(db: sqlite3.Connection) -> int:
    """Rebuild FAISS using SQLite document chunks as the source of truth."""

    chunks = db.execute(
        """
        SELECT id, content
        FROM document_chunks
        ORDER BY id
        """
    ).fetchall()

    vector_ids = [int(chunk["id"]) for chunk in chunks]

    if chunks:
        embeddings = generate_embeddings(
            [chunk["content"] for chunk in chunks]
        )
    else:
        embeddings = np.empty((0, DIMENSION), dtype=np.float32)

    # Replace FAISS only after all embeddings have been generated.
    rebuild_index(embeddings, vector_ids)

    # Synchronize SQLite metadata after the FAISS rebuild succeeds.
    try:
        db.execute(
            """
            UPDATE document_chunks
            SET faiss_id = id
            """
        )

        db.execute(
            """
            UPDATE documents
            SET status = 'indexed'
            WHERE id IN (
                SELECT DISTINCT document_id
                FROM document_chunks
            )
            """
        )

        db.commit()

    except Exception as database_error:
        db.rollback()
        raise RuntimeError(
            "FAISS was rebuilt successfully, but SQLite metadata "
            "could not be synchronized. Run the recovery again."
        ) from database_error

    return len(vector_ids)
