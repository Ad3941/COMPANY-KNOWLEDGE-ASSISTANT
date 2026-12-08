
import hashlib
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
import sqlite3

from app.database.connection import get_db
from app.database import repository
from app.services.text_extractor import extract_text
from app.services.chunker import chunk_text
from app.services.indexer import index_document_chunks
from app.services.embeddings import generate_embeddings
from app.services.vector_store import add_vectors, remove_vectors


router = APIRouter(prefix="/api/documents", tags=["Documents"])

UPLOAD_DIR = Path(__file__).resolve().parents[3] / "storage" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx"}
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: sqlite3.Connection = Depends(get_db)
):
    original_filename = Path(file.filename or "").name
    file_extension = Path(original_filename).suffix.lower()

    if not original_filename or file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, TXT, and DOCX files are allowed."
        )

    stored_filename = f"{uuid4().hex}{file_extension}"
    file_path = UPLOAD_DIR / stored_filename
    document = None
    indexing_failed = False

    try:
        content = await file.read(MAX_FILE_SIZE + 1)

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds the 10 MB limit."
            )

        file_hash = hashlib.sha256(content).hexdigest()

        existing_documents = repository.get_documents(db)

        for existing_document in existing_documents:
            existing_path = Path(existing_document.file_path)

            if existing_path.is_file():
                existing_content = existing_path.read_bytes()
                existing_hash = hashlib.sha256(
                    existing_content
                ).hexdigest()

                if existing_hash == file_hash:
                    raise HTTPException(
                        status_code=409,
                        detail="This document has already been uploaded."
                    )

        file_path.write_bytes(content)

        extracted_pages = extract_text(str(file_path))

        if not extracted_pages:
            raise HTTPException(
                status_code=400,
                detail="No extractable text found in the document."
            )

        extracted_chunks = []

        for page in extracted_pages:
            page_chunks = chunk_text(page["text"])

            for chunk in page_chunks:
                extracted_chunks.append({
                    "content": chunk,
                    "page_number": page["page_number"],
                })

        if not extracted_chunks:
            raise HTTPException(
                status_code=400,
                detail="No text chunks could be generated."
            )

        document = repository.create_document(
            db,
            {
                "filename": original_filename,
                "file_path": str(file_path),
                "file_type": file_extension.lstrip("."),
                "file_size": len(content),
                "status": "uploaded",
            }
        )

        chunks_data = [
            {
                "document_id": document.id,
                "chunk_index": index,
                "content": chunk["content"],
                "page_number": chunk["page_number"],
            }
            for index, chunk in enumerate(extracted_chunks)
        ]

        chunks = repository.create_chunks(db, chunks_data)

        try:
            total_indexed = index_document_chunks(
                db,
                document,
                chunks
            )

        except Exception as exc:
            indexing_failed = True

            raise HTTPException(
                status_code=500,
                detail=(
                    f"Document uploaded successfully, but indexing failed. "
                    f"Document ID: {document.id}. "
                    "The document remains saved with status 'uploaded'."
                )
            ) from exc

        return {
            "message": "Document uploaded and indexed successfully.",
            "document": {
                "id": document.id,
                "filename": document.filename,
                "file_type": document.file_type,
                "file_size": document.file_size,
                "status": document.status,
                "total_chunks": len(chunks),
                "indexed_chunks": total_indexed,
            }
        }

    except HTTPException:
        db.rollback()

        if not indexing_failed:
            if document:
                repository.delete_document(db, document.id)

            file_path.unlink(missing_ok=True)

        raise

    except Exception as exc:
        db.rollback()

        if not indexing_failed:
            if document:
                repository.delete_document(db, document.id)

            file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Document upload or indexing failed."
        ) from exc

    finally:
        await file.close()


@router.get("")
def list_documents(db: sqlite3.Connection = Depends(get_db)):
    documents = repository.get_documents(db)

    return [
        {
            "id": doc.id,
            "filename": doc.filename,
            "file_type": doc.file_type,
            "file_size": doc.file_size,
            "status": doc.status,
            "created_at": doc.created_at,
        }
        for doc in documents
    ]


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: sqlite3.Connection = Depends(get_db)
):
    document = repository.get_document(db, document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    chunks = repository.get_document_chunks(db, document_id)

    indexed_chunks = [
        chunk for chunk in chunks
        if chunk.faiss_id is not None
    ]

    vector_ids = [
        chunk.faiss_id for chunk in indexed_chunks
    ]

    embeddings = None

    if indexed_chunks:
        embeddings = generate_embeddings(
            [chunk.content for chunk in indexed_chunks]
        )

    vectors_removed = False

    try:
        remove_vectors(vector_ids)

        if vector_ids:
            vectors_removed = True

        deleted = repository.delete_document(
            db, document_id
        )

        if not deleted:
            raise RuntimeError("Document deletion failed.")

    except Exception as exc:
        db.rollback()

        if vectors_removed:
            try:
                add_vectors(embeddings, vector_ids)

            except Exception as recovery_error:
                raise HTTPException(
                    status_code=500,
                    detail=(
                        "Document deletion failed and FAISS "
                        "vector recovery also failed. "
                        "Manual consistency recovery is required."
                    )
                ) from recovery_error

        raise HTTPException(
            status_code=500,
            detail="Document deletion failed. FAISS recovery was attempted."
        ) from exc

    file_path = Path(document.file_path)
    file_path.unlink(missing_ok=True)

    return {
        "message": "Document deleted successfully.",
        "document_id": document_id,
        "removed_chunks": len(chunks),
        "removed_vectors": len(vector_ids),
    }


@router.get("/{document_id}")
def get_document(
    document_id: int,
    db: sqlite3.Connection = Depends(get_db)
):
    document = repository.get_document(db, document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "id": document.id,
        "filename": document.filename,
        "file_type": document.file_type,
        "file_size": document.file_size,
        "status": document.status,
        "created_at": document.created_at,
    }
