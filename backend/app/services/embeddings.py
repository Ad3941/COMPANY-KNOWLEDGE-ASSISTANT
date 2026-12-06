
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

_model = None


def get_model():
    """Load the embedding model once and reuse it."""
    global _model

    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)

    return _model


def generate_embeddings(texts: list[str]) -> np.ndarray:
    """Generate normalized embeddings for a list of texts."""
    if not texts:
        return np.empty((0, 384), dtype=np.float32)

    if any(not text or not text.strip() for text in texts):
        raise ValueError("Embedding input cannot contain empty text.")

    model = get_model()

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    embeddings = np.asarray(embeddings, dtype=np.float32)

    if embeddings.ndim != 2 or embeddings.shape[1] != 384:
        raise ValueError("Unexpected embedding dimensions.")

    if not np.isfinite(embeddings).all():
        raise ValueError("Generated embeddings contain invalid values.")

    return embeddings


def generate_query_embedding(query: str) -> np.ndarray:
    """Generate an embedding for one user question."""
    if not query or not query.strip():
        raise ValueError("Question cannot be empty.")

    return generate_embeddings([query])[0]
