Requirements Analysis
1. Project Overview
Project Name: Company Knowledge Assistant

Company Knowledge Assistant is a full-stack Retrieval-Augmented
Generation (RAG) chatbot that allows users to ask questions about
information contained in uploaded company documents. The system
retrieves relevant document content and uses a language model to
generate answers grounded in that content, with source information
returned alongside the answer.

The project is designed as a local demonstration application.
2. Project Objectives
- Allow users to upload company documents in supported formats.
- Extract readable text from uploaded documents.
- Divide extracted text into smaller overlapping chunks.
- Generate vector embeddings for document chunks.
- Store and search document vectors using FAISS.
- Store document metadata, chunks, conversations, and messages in
  SQLite.
- Retrieve relevant document content when a user asks a question.
- Generate answers using the Groq-hosted language model.
- Return document source information with answers.
- Allow users to view and manage conversation history and uploaded
  documents.
3. Functional Requirements
3.1 Document Management
- The system shall accept PDF, DOCX, and TXT files.
- The maximum supported upload size shall be 10 MB per file.
- The system shall reject unsupported file types.
- The system shall reject empty text documents.
- The system shall detect duplicate uploads using SHA-256 file hashes.
- The system shall extract text from uploaded documents.
- The system shall split extracted text into chunks of 100 tokens with
  20-token overlap.
- The system shall generate embeddings for document chunks and add
  them to the FAISS index.
- The system shall store document and chunk metadata in SQLite.
- The system shall allow users to view and delete uploaded documents.
3.2 Question Answering
- The system shall accept a user's question through the chat interface
  and backend API.
- The system shall generate an embedding for the question.
- The system shall retrieve relevant document chunks from FAISS.
- The system shall use retrieved document content as context for
  answer generation.
- The system shall generate responses using the Groq model
  openai/gpt-oss-20b.
- The system shall return source information, including available
  document names, page numbers, and excerpts.
- The system shall provide an information-not-found response when
  relevant information cannot be found in the uploaded documents.
- The system shall handle an LLM API failure gracefully.
3.3 Conversation Management
- The system shall create and maintain conversations.
- The system shall save conversation messages in SQLite.
- The system shall allow users to retrieve conversation history.
- The system shall allow users to delete conversations.
4. Non-Functional Requirements
4.1 Usability
- The application shall provide a web-based interface for document
  management and chat.
- The interface shall display answers and their available source
  references clearly.
- The interface shall provide feedback when an operation cannot be
  completed.
4.2 Reliability and Error Handling
- The backend shall validate uploaded files and incoming chat
  requests.
- The API shall return appropriate error responses for invalid
  requests and missing resources.
- The application shall handle language-model API failures without an
  unhandled application crash.
4.3 Data Persistence
- Document metadata, document chunks, conversations, and messages
  shall be stored in SQLite.
- Document vectors shall be stored in the FAISS vector index.
- The application shall retain its locally stored data between normal
  application restarts.
4.4 Maintainability
- The backend shall separate API routes, database operations, and RAG
  services into dedicated modules.
- Configuration and dependencies shall be documented for project
  setup.
5. Supported Document Formats and Processing
  Format                  Extension               Processing
  PDF                     .pdf                  Text extraction with
PyMuPDF, including page
information

  Word document           .docx                 Paragraph text
extraction with
python-docx
Plain text              .txt                  Text file reading
The extracted text is divided into 100-token chunks with 20-token
overlap before embedding and indexing.
6. Technology Requirements
  Area                      Technology
  Frontend                  Next.js with JavaScript
Backend API               FastAPI
Database                  SQLite
Database access           Python sqlite3
Data models               Python dataclasses
Vector database           FAISS
Embedding model           sentence-transformers/all-MiniLM-L6-v2
Embedding dimensions      384
Language model provider   Groq
Language model            openai/gpt-oss-20b
PDF extraction            PyMuPDF
DOCX extraction           python-docx
Chunk tokenization        tiktoken
7. System Limitations and Scope
- The application is intended for a local project demonstration.
- The supported upload formats are PDF, DOCX, and TXT.
- The maximum upload size is 10 MB per file.
- Answers depend on the content successfully extracted and indexed
  from uploaded documents.
- The system may not answer questions when the uploaded documents do
  not contain relevant information.
- Answer generation depends on availability of the configured Groq
  API.
- Authentication and multi-tenant access isolation are not included in
  the current project scope.