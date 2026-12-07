# Company Knowledge Assistant

A full-stack Retrieval-Augmented Generation (RAG) chatbot that answers questions from company documents. The system extracts PDF, DOCX, and TXT content, creates vector embeddings, stores vectors in FAISS, and uses Groq-hosted LLM generation to produce grounded answers with document and page citations.

## Features

- Upload PDF, DOCX, and TXT documents up to 10 MB
- Prevent duplicate uploads by comparing SHA-256 file hashes
- Extract text and split documents into 100-token chunks with 20-token overlap
- Generate 384-dimensional embeddings with `sentence-transformers/all-MiniLM-L6-v2`
- Retrieve relevant chunks from a persistent FAISS `IndexFlatIP` vector store
- Generate answers with Groq model `openai/gpt-oss-20b`
- Return source document names, pages, excerpts, and similarity scores
- Keep conversation history and restore or delete previous conversations
- Return a fixed “information not found” response when retrieved evidence is below the similarity threshold
- Delete documents and remove their associated vectors

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | Next.js 16, React 19, JavaScript |
| Backend | FastAPI, Pydantic, Uvicorn |
| Database | SQLite |
| Vector search | FAISS |
| Embeddings | Sentence Transformers, `all-MiniLM-L6-v2` |
| LLM | Groq API, `openai/gpt-oss-20b` |
| Document parsing | PyMuPDF, python-docx |
| Tests | pytest, FastAPI TestClient |

## Repository Structure

```text
company_knowledge_chatbot/
├── backend/
│   ├── app/
│   │   ├── api/             # Document, chat, and conversation endpoints
│   │   ├── database/        # SQLite connection, models, and repository
│   │   ├── services/        # Parsing, chunking, embeddings, FAISS, and RAG
│   │   └── main.py          # FastAPI application entry point
│   ├── tests/               # API and RAG pipeline tests
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── app/                 # Next.js pages and layouts
│   ├── components/          # Chat and document interface components
│   └── services/api.js       # Backend API client
├── docs/
│   ├── architecture.md
│   ├── requirement-analysis.md
│   └── rag-testing-report.md
├── sample_documents/        # Sample company policy documents
└── storage/
    ├── uploads/             # Uploaded document files
    └── vector_index/        # Persistent FAISS index
```

## Prerequisites

- Windows PowerShell
- Python 3.11 or newer
- Node.js 20 or newer
- npm
- A Groq API key

## Setup

### 1. Clone the Repository

```powershell
git clone <repository-url>
cd company_knowledge_chatbot
```

### 2. Configure the Backend

From the repository root:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pytest httpx
Copy-Item .env.example .env
```

Open `backend/.env` and replace the placeholder with a valid Groq API key:

```dotenv
GROQ_API_KEY=your_groq_api_key_here
DATABASE_URL=sqlite:///./company_knowledge.db
FAISS_INDEX_PATH=../storage/vector_index/company_knowledge.faiss
UPLOAD_DIR=../storage/uploads
```

The SQLite database is initialized automatically when the backend starts.

### 3. Configure the Frontend

Open a second PowerShell window from the repository root:

```powershell
cd frontend
npm install
```

The frontend uses `http://127.0.0.1:8000` by default. To use a different backend URL, create `frontend/.env.local`:

```dotenv
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

## Running the Application

Start the backend from `backend/`:

```powershell
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Start the frontend from `frontend/`:

```powershell
npm run dev
```

Open:

- Frontend: http://localhost:3000
- Backend health check: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

## API Overview

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Verify that the backend is available |
| `POST` | `/api/documents/upload` | Upload and index a PDF, DOCX, or TXT file |
| `GET` | `/api/documents` | List uploaded documents |
| `GET` | `/api/documents/{document_id}` | Get document metadata |
| `DELETE` | `/api/documents/{document_id}` | Delete a document and its vectors |
| `POST` | `/api/chat` | Ask a question and create or continue a conversation |
| `GET` | `/api/conversations` | List saved conversations |
| `GET` | `/api/conversations/{conversation_id}` | Open a conversation and its messages |
| `DELETE` | `/api/conversations/{conversation_id}` | Delete a conversation |

### Example Chat Request

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/chat" `
  -H "Content-Type: application/json" `
  -d '{\"question\":\"How many days of annual leave do employees receive?\"}'
```

To continue a conversation, include the returned `conversation_id`:

```json
{
  "question": "What about sick leave?",
  "conversation_id": 1
}
```

## RAG Data Flow

1. A PDF, DOCX, or TXT file is uploaded.
2. Text is extracted, including PDF page numbers.
3. Text is split into overlapping token chunks.
4. Sentence Transformer embeddings are generated and normalized.
5. Chunk vectors are stored in FAISS using SQLite chunk IDs.
6. A chat question is embedded and matched against the vector index.
7. The top three chunks are checked against a 0.40 similarity threshold.
8. Accepted chunks are added to a strict RAG prompt.
9. Groq generates a grounded answer or the system returns the not-found response.
10. The answer, source metadata, and retrieval diagnostics are persisted and returned.

## Testing

Run the backend tests with an activated virtual environment:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest -v
```

The tests isolate SQLite and FAISS state in temporary directories, so they do not modify the real application database or vector index.

Run the frontend lint check:

```powershell
cd frontend
npm run lint
```

Create a frontend production build:

```powershell
npm run build
```

## Quality Evaluation

See [docs/rag-testing-report.md](docs/rag-testing-report.md) for the documented 15-question RAG evaluation. The report covers factual, paraphrased, multi-chunk, multi-document, and unanswerable questions.

## Storage and Local Data

Runtime data is stored locally:

- `backend/company_knowledge.db` contains documents, chunks, conversations, and messages
- `storage/vector_index/company_knowledge.faiss` contains document embeddings
- `storage/uploads/` contains uploaded source files

The database and FAISS index are local runtime artifacts and should not contain sensitive credentials. API keys must remain in `backend/.env`, which is ignored by Git.

## Troubleshooting

### `GROQ_API_KEY is not configured`

Confirm that `backend/.env` exists and contains a valid `GROQ_API_KEY`. Restart Uvicorn after changing environment variables.

### The frontend cannot reach the backend

Verify that Uvicorn is running on port 8000 and that `NEXT_PUBLIC_API_URL` points to the correct backend base URL.

### A document returns no extractable text

Only text-based PDF content is supported. Scanned PDFs without OCR, corrupted files, and files without extractable text may be rejected.

### Answers are missing for valid paraphrases

The current retrieval threshold is 0.40. Review retrieval diagnostics in the chat API response and tune `SIMILARITY_THRESHOLD` in `backend/app/services/retriever.py` as needed.