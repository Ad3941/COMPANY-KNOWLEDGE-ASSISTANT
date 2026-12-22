
import re


SUPPORTED_EXTENSIONS = ("pdf", "docx", "txt", "md", "csv")


def evaluate_citations(
    generated_answer: str,
    retrieved_chunks: list[dict],
) -> dict:

    answer = generated_answer or ""
    normalized_answer = answer.lower()

    retrieved_documents = {
        str(chunk.get("document_name", "")).strip().lower()
        for chunk in retrieved_chunks
        if chunk.get("document_name")
    }

    retrieved_documents.discard("")

    referenced_documents = {
        document
        for document in retrieved_documents
        if document in normalized_answer
    }

    # Validate numbered source references.
    source_labels = re.findall(
        r"\bSource\s+(\d+)\b",
        answer,
        flags=re.IGNORECASE,
    )

    invalid_source_numbers = [
        int(label)
        for label in source_labels
        if int(label) < 1 or int(label) > len(retrieved_chunks)
    ]

    # Remove known filenames before checking for unknown filenames.
    remaining_answer = answer

    for document_name in retrieved_documents:
        remaining_answer = re.sub(
            re.escape(document_name),
            "",
            remaining_answer,
            flags=re.IGNORECASE,
        )

    # Match filename tokens without capturing surrounding sentence text.
    filename_pattern = (
        r"(?<![\w.-])"
        r"([\w-]+\.(?:" + "|".join(SUPPORTED_EXTENSIONS) + r"))"
        r"\b"
    )

    filename_references = re.findall(
        filename_pattern,
        remaining_answer,
        flags=re.IGNORECASE,
    )

    invalid_document_references = sorted({
        filename
        for filename in filename_references
        if filename.lower() not in retrieved_documents
    })

    metadata_valid = all(
        chunk.get("document_id") is not None
        and chunk.get("chunk_id") is not None
        and bool(chunk.get("document_name"))
        for chunk in retrieved_chunks
    )

    passed = (
        metadata_valid
        and not invalid_source_numbers
        and not invalid_document_references
    )

    return {
        "passed": passed,
        "metadata_valid": metadata_valid,
        "retrieved_source_count": len(retrieved_documents),
        "referenced_document_count": len(referenced_documents),
        "invalid_source_numbers": invalid_source_numbers,
        "invalid_document_references": invalid_document_references,
        "explanation": (
            "Retrieved source metadata and detected references are valid."
            if passed
            else "Invalid source metadata or an unsupported source reference was detected."
        ),
    }
