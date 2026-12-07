import tiktoken

CHUNK_SIZE = 100
CHUNK_OVERLAP = 20

encoding = tiktoken.get_encoding("cl100k_base")


def chunk_text(text: str) -> list[str]:
    """
    Split text into token-based chunks.
    Each chunk contains up to 100 tokens,
    with 20 tokens overlapping between chunks.
    """
    if not text or not text.strip():
        return []

    tokens = encoding.encode(text)

    chunks = []
    start = 0

    while start < len(tokens):
        end = start + CHUNK_SIZE
        chunk_tokens = tokens[start:end]
        chunks.append(encoding.decode(chunk_tokens))

        if end >= len(tokens):
            break

        start = end - CHUNK_OVERLAP

    return chunks