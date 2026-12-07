from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Optional
import sqlite3


def _parse_datetime(value: Optional[str | datetime]) -> Optional[datetime]:
    if value is None or isinstance(value, datetime):
        return value
    return datetime.fromisoformat(value)


@dataclass
class Document:
    id: Optional[int] = None
    filename: str = ""
    file_path: str = ""
    file_type: str = ""
    file_size: int = 0
    status: str = "uploaded"
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @classmethod
    def from_row(cls, row: Optional[sqlite3.Row]) -> Optional["Document"]:
        if row is None:
            return None
        return cls(
            id=row["id"],
            filename=row["filename"],
            file_path=row["file_path"],
            file_type=row["file_type"],
            file_size=row["file_size"],
            status=row["status"],
            created_at=_parse_datetime(row["created_at"]),
        )


@dataclass
class DocumentChunk:
    id: Optional[int] = None
    document_id: int = 0
    chunk_index: int = 0
    content: str = ""
    page_number: Optional[int] = None
    faiss_id: Optional[int] = None

    @classmethod
    def from_row(cls, row: Optional[sqlite3.Row]) -> Optional["DocumentChunk"]:
        if row is None:
            return None
        return cls(
            id=row["id"],
            document_id=row["document_id"],
            chunk_index=row["chunk_index"],
            content=row["content"],
            page_number=row["page_number"],
            faiss_id=row["faiss_id"],
        )


@dataclass
class Conversation:
    id: Optional[int] = None
    title: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @classmethod
    def from_row(cls, row: Optional[sqlite3.Row]) -> Optional["Conversation"]:
        if row is None:
            return None
        return cls(
            id=row["id"],
            title=row["title"],
            created_at=_parse_datetime(row["created_at"]),
            updated_at=_parse_datetime(row["updated_at"]),
        )


@dataclass
class Message:
    id: Optional[int] = None
    conversation_id: int = 0
    role: str = ""
    content: str = ""
    sources: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @classmethod
    def from_row(cls, row: Optional[sqlite3.Row]) -> Optional["Message"]:
        if row is None:
            return None
        return cls(
            id=row["id"],
            conversation_id=row["conversation_id"],
            role=row["role"],
            content=row["content"],
            sources=row["sources"],
            created_at=_parse_datetime(row["created_at"]),
        )