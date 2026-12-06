
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import engine, Base
from app.database import models
from app.api.documents import router as documents_router
from app.api.chat import router as chat_router
from app.api.conversations import router as conversations_router




app = FastAPI(
    title="Company Knowledge Chatbot",
    description="A document-based AI chatbot using Retrieval-Augmented Generation (RAG).",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

# CORS configuration for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Company Knowledge Chatbot API is working."
    }

app.include_router(documents_router)

app.include_router(chat_router)

app.include_router(conversations_router)