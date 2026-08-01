# RecallAI

RecallAI is a Retrieval-Augmented Generation (RAG) backend that lets you upload documents (PDF, TXT, DOCX, CSV) into sessions and chat with an LLM about their contents.

> **Note:** The frontend is a work in progress. This README covers the `backend/` project only.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [API Endpoints](#api-endpoints)
- [Project Structure](#project-structure)
- [Running Tests](#running-tests)

## Features

- **Session-based document management** — Create sessions, attach documents, and list them per session.
- **Multi-format document ingestion** — Extracts text from PDF, TXT, DOCX, and CSV files.
- **Vector search** — Document chunks are embedded and indexed in ChromaDB for semantic retrieval.
- **Real-time chat** — WebSocket endpoint streams LLM responses grounded on the relevant document chunks.
- **Soft deletion** — Sessions are soft-deleted; their documents are flagged as unavailable.
- **Persistent chat history** — Conversation messages are stored per session in MongoDB.

## Architecture

The backend is organized in three storage layers:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Metadata | SQLite (SQLAlchemy ORM) | Sessions and documents |
| Messages | MongoDB (Motor) | Chat history per session |
| Vectors | ChromaDB (PersistentClient) | Embedded document chunks for retrieval |

The request flow is:

```
Client ──HTTP/WebSocket──> FastAPI (rag/routes.py)
                              │
                              ├── SessionService (SQLite)
                              ├── VectorStoreService (ChromaDB)
                              └── MessageService (MongoDB)
                                      │
                                      ▼
                            rag_agent.llm() ──> ChatOllama (qwen2.5:3b)
```

## Tech Stack

- **Python 3.13+**
- **FastAPI** — REST + WebSocket API
- **LangChain** (`langchain-ollama`, `langchain-text-splitters`) — LLM orchestration and text splitting
- **Ollama** — Local LLM runtime (`qwen2.5:3b` model)
- **ChromaDB** — Vector store
- **SQLAlchemy** — ORM for SQLite metadata
- **Motor** — Async MongoDB driver for chat messages
- **Polars** — CSV parsing
- **pypdf / python-docx** — Document text extraction
- **pytest + pytest-asyncio** — Testing

## Getting Started

### Prerequisites

- Python 3.13+
- [Ollama](https://ollama.com) installed and running locally
- MongoDB running locally (default `mongodb://localhost:27017`)

### 1. Install dependencies

The project uses `uv`:

```bash
cd backend
uv sync
```

### 2. Pull the LLM model

```bash
ollama pull qwen2.5:3b
```

### 3. Configure environment variables

Copy or create the `backend/.env` file (see [Environment Variables](#environment-variables)).

### 4. Initialize the database

Create the SQLite tables:

```bash
cd backend
uv run python models/pg_models.py
```

### 5. Run the server

```bash
cd backend
uv run uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`. Interactive docs (Swagger UI) at `http://localhost:8000/docs`.

## Environment Variables

Defined in `backend/.env`:

| Variable | Description | Example |
|----------|-------------|---------|
| `SQLITE_URI` | SQLAlchemy connection string for session/document metadata | `sqlite:///C:/.../backend/sqlitedb/recallai.db` |
| `MONGO_URI` | MongoDB connection string | `mongodb://admin:password@localhost:27017` |
| `MONGO_DB_NAME` | MongoDB database name | `recallai` |
| `MONGO_TEST_DB_NAME` | MongoDB database used by tests | `recallai_test` |
| `CHROMA_DB_PATH` | ChromaDB persistence directory | `C:/.../backend/chromadb` |
| `CHROMA_COLLECTION_NAME` | ChromaDB collection name | `myDocuments` |

## API Endpoints

All routes are prefixed with `/rag`.

### Sessions

| Method | Endpoint | Description | Request Body | Response |
|--------|----------|-------------|--------------|----------|
| `POST` | `/session/create` | Create a session | `SessionSchemaInput` | `201` — `SessionSchemaOutput` |
| `GET` | `/session/list` | List active sessions | — | `200` — `ListSessionsOutput` |
| `GET` | `/session/{sess_id}/documents` | List documents in a session | — | `200` — `SessionDocumentsOutput` |
| `DELETE` | `/session/delete/{session_id}` | Soft-delete a session and its messages | — | `204` — No Content |

### Documents

| Method | Endpoint | Description | Request Body | Response |
|--------|----------|-------------|--------------|----------|
| `POST` | `/session/{sess_id}/documents/add` | Add documents to a session and index them | `PathsSchemaInput` | `200` — `AddDocumentsOutput` |

### Chat

| Method | Endpoint | Description | Request Body | Response |
|--------|----------|-------------|--------------|----------|
| `WS` | `/chat/{session_id}` | Real-time chat with the RAG agent | `UserQuerySchema` (JSON) | Streams `MessageSchema` |
| `GET` | `/session/{session_id}/messages` | List all chat messages in a session | — | `200` — `ListChatMessagesOutput` |

### Supported document formats

- `.pdf`
- `.txt`
- `.md`
- `.docx`
- `.csv`

## Project Structure

```
backend/
├── main.py                     # FastAPI app entrypoint (CORS + router registration)
├── pyproject.toml              # Project config and dependencies
├── db/
│   └── engine.py               # SQLAlchemy engine (SQLite)
├── models/
│   └── pg_models.py            # SQLAlchemy models: Session, Document
├── mongo/
│   └── mongo_db.py             # Async MongoDB client
├── rag/
│   ├── routes.py               # FastAPI REST + WebSocket routes
│   ├── rag_agent.py            # LLM invocation (ChatOllama)
│   ├── tools.py                # Document extraction + text splitting
│   ├── vector_store_service.py # ChromaDB operations
│   ├── session_service.py      # Session/document business logic
│   ├── message_service.py      # MongoDB message operations
│   ├── schemas/                # Pydantic request/response models
│   └── tests/
│       └── integration/        # pytest integration tests
├── sqlitedb/                   # SQLite database file
├── chromadb/                   # ChromaDB persistence
└── docs/                       # Sample documents
```

## Running Tests

Integration tests require a running MongoDB instance (uses `MONGO_TEST_DB_NAME`).

```bash
cd backend
uv run pytest
```
