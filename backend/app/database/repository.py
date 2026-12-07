import sqlite3
from datetime import UTC, datetime
from typing import Optional

from app.database.models import (
    Document,
    DocumentChunk,
    Conversation,
    Message,
)


def create_document(db: sqlite3.Connection, document_data: dict) -> Document:
    created_at = document_data.get("created_at") or datetime.now(UTC).isoformat()
    if isinstance(created_at, datetime):
        created_at = created_at.isoformat()

    status = document_data.get("status", "uploaded")

    cursor = db.execute(
        """
        INSERT INTO documents (filename, file_path, file_type, file_size, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            document_data["filename"],
            document_data["file_path"],
            document_data["file_type"],
            document_data["file_size"],
            status,
            created_at,
        ),
    )
    db.commit()
    return get_document(db, cursor.lastrowid)


def get_documents(db: sqlite3.Connection) -> list[Document]:
    rows = db.execute("SELECT * FROM documents").fetchall()
    return [Document.from_row(row) for row in rows]


def get_document(db: sqlite3.Connection, document_id: int) -> Optional[Document]:
    row = db.execute(
        "SELECT * FROM documents WHERE id = ?",
        (document_id,),
    ).fetchone()
    return Document.from_row(row)


def delete_document(db: sqlite3.Connection, document_id: int) -> bool:
    cursor = db.execute(
        "DELETE FROM documents WHERE id = ?",
        (document_id,),
    )
    db.commit()
    return cursor.rowcount > 0


def create_chunks(db: sqlite3.Connection, chunks_data: list[dict]) -> list[DocumentChunk]:
    created_chunks: list[DocumentChunk] = []

    for chunk_data in chunks_data:
        cursor = db.execute(
            """
            INSERT INTO document_chunks (document_id, chunk_index, content, page_number, faiss_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                chunk_data["document_id"],
                chunk_data["chunk_index"],
                chunk_data["content"],
                chunk_data.get("page_number"),
                chunk_data.get("faiss_id"),
            ),
        )
        created_chunks.append(
            DocumentChunk(
                id=cursor.lastrowid,
                document_id=chunk_data["document_id"],
                chunk_index=chunk_data["chunk_index"],
                content=chunk_data["content"],
                page_number=chunk_data.get("page_number"),
                faiss_id=chunk_data.get("faiss_id"),
            )
        )

    db.commit()
    return created_chunks


def get_document_chunks(db: sqlite3.Connection, document_id: int) -> list[DocumentChunk]:
    rows = db.execute(
        "SELECT * FROM document_chunks WHERE document_id = ? ORDER BY chunk_index ASC",
        (document_id,),
    ).fetchall()
    return [DocumentChunk.from_row(row) for row in rows]


def get_chunk_by_id(db: sqlite3.Connection, chunk_id: int) -> Optional[DocumentChunk]:
    row = db.execute(
        "SELECT * FROM document_chunks WHERE id = ?",
        (chunk_id,),
    ).fetchone()
    return DocumentChunk.from_row(row)


def update_chunks_faiss_and_document_status(
    db: sqlite3.Connection,
    document: Document,
    chunks: list[DocumentChunk],
    status: str = "indexed",
) -> None:
    db.executemany(
        "UPDATE document_chunks SET faiss_id = ? WHERE id = ?",
        [(chunk.id, chunk.id) for chunk in chunks],
    )
    db.execute(
        "UPDATE documents SET status = ? WHERE id = ?",
        (status, document.id),
    )
    db.commit()

    for chunk in chunks:
        chunk.faiss_id = chunk.id
    document.status = status


def create_conversation(db: sqlite3.Connection, title: Optional[str] = None) -> Conversation:
    now = datetime.now(UTC).isoformat()
    cursor = db.execute(
        """
        INSERT INTO conversations (title, created_at, updated_at)
        VALUES (?, ?, ?)
        """,
        (title, now, now),
    )
    db.commit()
    return get_conversation(db, cursor.lastrowid)


def get_conversations(db: sqlite3.Connection) -> list[Conversation]:
    rows = db.execute("SELECT * FROM conversations").fetchall()
    return [Conversation.from_row(row) for row in rows]


def get_conversation(db: sqlite3.Connection, conversation_id: int) -> Optional[Conversation]:
    row = db.execute(
        "SELECT * FROM conversations WHERE id = ?",
        (conversation_id,),
    ).fetchone()
    return Conversation.from_row(row)


def create_message(
    db: sqlite3.Connection,
    conversation_id: int,
    role: str,
    content: str,
    sources: Optional[str] = None,
) -> Message:
    now = datetime.now(UTC).isoformat()
    cursor = db.execute(
        """
        INSERT INTO messages (conversation_id, role, content, sources, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (conversation_id, role, content, sources, now),
    )
    db.execute(
        "UPDATE conversations SET updated_at = ? WHERE id = ?",
        (now, conversation_id),
    )
    db.commit()

    row = db.execute(
        "SELECT * FROM messages WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    return Message.from_row(row)


def get_conversation_messages(db: sqlite3.Connection, conversation_id: int) -> list[Message]:
    rows = db.execute(
        """
        SELECT * FROM messages
        WHERE conversation_id = ?
        ORDER BY created_at ASC, id ASC
        """,
        (conversation_id,),
    ).fetchall()
    return [Message.from_row(row) for row in rows]


def delete_conversation(db: sqlite3.Connection, conversation_id: int) -> bool:
    cursor = db.execute(
        "DELETE FROM conversations WHERE id = ?",
        (conversation_id,),
    )
    db.commit()
    return cursor.rowcount > 0