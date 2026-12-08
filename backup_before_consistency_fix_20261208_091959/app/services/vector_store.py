
from pathlib import Path
from threading import RLock

import faiss
import numpy as np


DIMENSION = 384

INDEX_DIR = (
    Path(__file__).resolve().parents[3]
    / "storage"
    / "vector_index"
)

INDEX_PATH = INDEX_DIR / "company_knowledge.faiss"

_lock = RLock()
_index = None


def get_index():
    """Load the saved FAISS index or create a new one."""
    global _index

    with _lock:
        if _index is None:
            INDEX_DIR.mkdir(parents=True, exist_ok=True)

            if INDEX_PATH.exists():
                _index = faiss.read_index(str(INDEX_PATH))
            else:
                base_index = faiss.IndexFlatIP(DIMENSION)
                _index = faiss.IndexIDMap2(base_index)

        if _index.d != DIMENSION:
            raise ValueError("FAISS index dimension does not match.")

        return _index


def save_index():
    """Persist the current FAISS index safely."""
    with _lock:
        index = get_index()
        INDEX_DIR.mkdir(parents=True, exist_ok=True)

        temporary_path = INDEX_PATH.with_suffix(".tmp")

        try:
            faiss.write_index(index, str(temporary_path))
            temporary_path.replace(INDEX_PATH)

        except Exception:
            temporary_path.unlink(missing_ok=True)
            raise


def get_vector_ids() -> set[int]:
    """Return all vector IDs currently stored in FAISS."""
    with _lock:
        index = get_index()

        if index.ntotal == 0:
            return set()

        return {
            int(vector_id)
            for vector_id in faiss.vector_to_array(index.id_map)
        }


def rebuild_index(
    vectors: np.ndarray,
    vector_ids: list[int],
):
    """Build and persist a replacement FAISS index safely."""

    global _index

    vectors = np.asarray(vectors, dtype=np.float32)
    ids = np.asarray(vector_ids, dtype=np.int64)

    if vectors.ndim != 2 or vectors.shape[1] != DIMENSION:
        raise ValueError("Invalid embedding dimensions.")

    if len(vectors) != len(ids):
        raise ValueError("Vector and ID counts do not match.")

    if not np.isfinite(vectors).all():
        raise ValueError("Vectors contain invalid values.")

    if len(np.unique(ids)) != len(ids):
        raise ValueError("Duplicate vector IDs were provided.")

    with _lock:
        INDEX_DIR.mkdir(parents=True, exist_ok=True)

        base_index = faiss.IndexFlatIP(DIMENSION)
        new_index = faiss.IndexIDMap2(base_index)

        if len(ids) > 0:
            new_index.add_with_ids(vectors, ids)

        temporary_path = INDEX_PATH.with_suffix(".tmp")

        try:
            faiss.write_index(new_index, str(temporary_path))
            temporary_path.replace(INDEX_PATH)

        except Exception:
            temporary_path.unlink(missing_ok=True)
            raise

        # Replace the active index only after successful persistence.
        _index = new_index


def add_vectors(vectors: np.ndarray, vector_ids: list[int]):
    """Add embeddings using SQLite chunk IDs as FAISS IDs safely."""

    vectors = np.asarray(vectors, dtype=np.float32)
    ids = np.asarray(vector_ids, dtype=np.int64)

    if vectors.ndim != 2 or vectors.shape[1] != DIMENSION:
        raise ValueError("Invalid embedding dimensions.")

    if len(vectors) != len(ids):
        raise ValueError("Vector and ID counts do not match.")

    if len(ids) == 0:
        return

    if not np.isfinite(vectors).all():
        raise ValueError("Vectors contain invalid values.")

    if len(np.unique(ids)) != len(ids):
        raise ValueError("Duplicate vector IDs were provided.")

    global _index

    with _lock:
        index = get_index()

        existing_ids = get_vector_ids()

        if any(int(vector_id) in existing_ids for vector_id in ids):
            raise ValueError("One or more vector IDs already exist.")

        previous_index = faiss.clone_index(index)

        try:
            index.add_with_ids(vectors, ids)
            save_index()

        except Exception:
            _index = previous_index
            raise


def search_vectors(query_vector: np.ndarray, top_k: int = 3):
    """Return matching FAISS IDs and similarity scores."""

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    vector = np.asarray(query_vector, dtype=np.float32)

    if vector.ndim == 1:
        vector = vector.reshape(1, -1)

    if vector.shape != (1, DIMENSION):
        raise ValueError("Invalid query embedding dimensions.")

    if not np.isfinite(vector).all():
        raise ValueError("Query vector contains invalid values.")

    with _lock:
        index = get_index()

        if index.ntotal == 0:
            return []

        scores, ids = index.search(
            vector,
            min(top_k, index.ntotal),
        )

        return [
            {
                "faiss_id": int(vector_id),
                "score": float(score),
            }
            for score, vector_id in zip(scores[0], ids[0])
            if vector_id != -1
        ]


def remove_vectors(vector_ids: list[int]):
    """Remove vectors belonging to deleted document chunks."""

    ids = np.asarray(vector_ids, dtype=np.int64)

    if len(ids) == 0:
        return

    global _index

    with _lock:
        index = get_index()
        previous_index = faiss.clone_index(index)

        try:
            index.remove_ids(ids)
            save_index()

        except Exception:
            _index = previous_index
            raise
