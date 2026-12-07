
import json

from fastapi import APIRouter, Depends, HTTPException
import sqlite3

from app.database.connection import get_db
from app.database import repository


router = APIRouter(
    prefix="/api/conversations",
    tags=["Conversations"]
)


@router.get("")
def list_conversations(db: sqlite3.Connection = Depends(get_db)):
    conversations = repository.get_conversations(db)

    return [
        {
            "id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at,
        }
        for conversation in conversations
    ]


@router.get("/{conversation_id}")
def get_conversation(
    conversation_id: int,
    db: sqlite3.Connection = Depends(get_db)
):
    conversation = repository.get_conversation(
        db, conversation_id
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    messages = repository.get_conversation_messages(
        db, conversation_id
    )

    return {
        "id": conversation.id,
        "title": conversation.title,
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at,
        "messages": [
            {
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "sources": (
                    json.loads(message.sources)
                    if message.sources
                    else []
                ),
                "created_at": message.created_at,
            }
            for message in messages
        ],
    }


@router.delete("/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    db: sqlite3.Connection = Depends(get_db)
):
    deleted = repository.delete_conversation(
        db, conversation_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "message": "Conversation deleted successfully.",
        "conversation_id": conversation_id,
    }
