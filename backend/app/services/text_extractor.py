
from pathlib import Path

import pymupdf
from docx import Document


def extract_text(file_path: str) -> list[dict]:
    """
    Extract text from PDF, DOCX, or TXT files.

    Returns a list containing extracted text and page numbers.
    """

    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    if not file_path.exists():
        raise FileNotFoundError("Document file not found.")

    extracted_pages = []

    try:
        if extension == ".pdf":
            with pymupdf.open(file_path) as pdf:
                for page_number, page in enumerate(pdf, start=1):
                    text = page.get_text().strip()

                    if text:
                        extracted_pages.append({
                            "page_number": page_number,
                            "text": text
                        })

        elif extension == ".docx":
            document = Document(file_path)

            text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
                if paragraph.text.strip()
            )

            if text:
                extracted_pages.append({
                    "page_number": None,
                    "text": text
                })

        elif extension == ".txt":
            text = file_path.read_text(
                encoding="utf-8-sig"
            ).strip()

            if text:
                extracted_pages.append({
                    "page_number": None,
                    "text": text
                })

        else:
            raise ValueError("Unsupported file format.")

    except (pymupdf.FileDataError, UnicodeDecodeError) as exc:
        raise ValueError(
            "Document is corrupted or cannot be decoded."
        ) from exc

    return extracted_pages
