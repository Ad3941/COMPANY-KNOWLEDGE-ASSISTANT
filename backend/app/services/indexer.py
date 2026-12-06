
from sqlalchemy.orm import Session

from app.database.models import Document
from app.services.embeddings import generate_embeddings
from app.services.vector_store import add_vectors, remove_vectors


def index_document_chunks(
    db: Session,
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

        for chunk in chunks:
            chunk.faiss_id = chunk.id

        document.status = "indexed"
        db.commit()

        return len(chunks)

    except Exception:
        db.rollback()

        # Remove vectors only if this operation successfully added them.
        if vectors_added:
            remove_vectors(vector_ids)

        raise
