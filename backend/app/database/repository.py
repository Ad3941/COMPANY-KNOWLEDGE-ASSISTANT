
from sqlalchemy.orm import Session

from app.database.models import (
    Document,
    DocumentChunk,
    Conversation,
    Message,
)

def create_document(db: Session, document_data: dict):
    document = Document(**document_data)
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


def get_documents(db: Session):
    return db.query(Document).all()


def get_document(db: Session, document_id: int):
    return db.query(Document).filter(
        Document.id == document_id
    ).first()


def delete_document(db: Session, document_id: int):
    document = get_document(db, document_id)

    if document:
        db.delete(document)
        db.commit()
        return True

    return False

def create_chunks(db: Session, chunks_data: list):
    chunks = [
        DocumentChunk(**chunk_data)
        for chunk_data in chunks_data
    ]

    db.add_all(chunks)
    db.commit()

    return chunks


def get_document_chunks(db: Session, document_id: int):
    return db.query(DocumentChunk).filter(
        DocumentChunk.document_id == document_id
    ).all()


def create_conversation(db: Session, title: str = None):
    conversation = Conversation(title=title)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def get_conversations(db: Session):
    return db.query(Conversation).all()


def get_conversation(db: Session, conversation_id: int):
    return db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()

def create_message(
    db: Session,
    conversation_id: int,
    role: str,
    content: str,
    sources: str = None,
):
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        sources=sources,
    )

    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_conversation_messages(db: Session, conversation_id: int):
    return db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at).all()



def delete_conversation(db: Session, conversation_id: int):
    conversation = get_conversation(db, conversation_id)

    if conversation:
        db.delete(conversation)
        db.commit()
        return True

    return False
