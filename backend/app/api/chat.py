
import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database import repository

from app.services.retriever import retrieve_relevant_chunks
from app.services.prompt_builder import (
    build_rag_prompt,
    NOT_FOUND_MESSAGE,
)
from app.services.llm_service import generate_answer


router = APIRouter(prefix="/api/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1)
    conversation_id: int | None = None


def build_retrieval_query(
    question: str,
    conversation_history: list[dict],
) -> str:

    question_words = question.strip().lower().split()

    follow_up_starters = (
        "what about",
        "how about",
        "and ",
        "what is",
        "how many",
        "how much",
        "tell me more",
        "explain that",
        "what else",
    )

    is_follow_up = (
        len(question_words) <= 8
        or question.strip().lower().startswith(follow_up_starters)
    )

    if not is_follow_up:
        return question

    previous_user_questions = [
        message["content"]
        for message in conversation_history
        if message.get("role") == "user"
        and message.get("content")
    ]

    if not previous_user_questions:
        return question

    previous_question = previous_user_questions[-1]

    return (
        f"Previous user question: {previous_question}\n"
        f"Current follow-up question: {question}"
    )


@router.post("")
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty.",
        )

    if request.conversation_id is not None:
        conversation = repository.get_conversation(
            db,
            request.conversation_id,
        )

        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

    else:
        conversation = repository.create_conversation(
            db,
            title=question[:250],
        )

    try:
        user_message = repository.create_message(
            db,
            conversation.id,
            "user",
            question,
        )

        all_messages = repository.get_conversation_messages(
            db,
            conversation.id,
        )

        conversation_history = [
            {
                "role": message.role,
                "content": message.content,
            }
            for message in all_messages
            if message.id != user_message.id
        ]

        retrieval_query = build_retrieval_query(
            question,
            conversation_history,
        )

        # Retrieve chunks with similarity diagnostics
        retrieval_diagnostics = retrieve_relevant_chunks(
            db,
            retrieval_query,
        )

        # Only accepted chunks are used as LLM evidence
        retrieved_chunks = [
            chunk
            for chunk in retrieval_diagnostics
            if chunk["passed_threshold"]
        ]

        prompt = build_rag_prompt(
            question,
            retrieved_chunks,
            conversation_history,
        )

        answer = (
            generate_answer(prompt)
            if retrieved_chunks
            else NOT_FOUND_MESSAGE
        )

        # Sources used for the answer
        sources = [
            {
                "chunk_id": chunk["chunk_id"],
                "document_id": chunk["document_id"],
                "document_name": chunk["document_name"],
                "page_number": chunk["page_number"],
                "excerpt": chunk["content"][:500],
                "similarity_score": chunk["score"],
                "threshold": chunk["threshold"],
            }
            for chunk in retrieved_chunks
        ]

        repository.create_message(
            db,
            conversation.id,
            "assistant",
            answer,
            sources=json.dumps(sources),
        )

        return {
            "conversation_id": conversation.id,
            "question": question,
            "answer": answer,
            "sources": sources,

            # All retrieved chunks, including rejected chunks
            "retrieval_diagnostics": [
                {
                    "chunk_id": chunk["chunk_id"],
                    "document_name": chunk["document_name"],
                    "similarity_score": chunk["score"],
                    "threshold": chunk["threshold"],
                    "passed": chunk["passed_threshold"],
                }
                for chunk in retrieval_diagnostics
            ],
        }

    except HTTPException:
        raise

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to process your question. Please try again.",
        ) from exc
