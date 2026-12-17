# AI-Powered Hotel Admin Assistant

Learning MVP: Angular frontend + Python FastAPI backend + Gemini embeddings + Groq-hosted LLM + ChromaDB RAG.

## Architecture

- Angular: chat UI and PDF upload UI
- FastAPI: REST API
- Groq: LLM inference provider (the model is configured using `GROQ_MODEL`)
- Gemini: document and question embeddings (`gemini-embedding-001`)
- ChromaDB: vector storage and semantic retrieval

This is a learning starter, not a production-ready hotel administration system. The MySQL booking integration and authenticated tool-calling flow are intentionally left as next steps.

## 1. Backend setup (Windows PowerShell)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and add your Gemini API key, Groq API key, and a model currently available in your Groq account.

Run:

```powershell
uvicorn app.main:app --reload --port 8000
```

Swagger: http://localhost:8000/docs

Upload a PDF using `POST /api/documents/upload`, then ask a question using `POST /api/chat`.

## 2. Angular frontend

The complete Angular app is in `frontend/`, including the chat and document-upload features.
From the project root, install dependencies and start it with:

```powershell
cd frontend
npm install
npm start
```

Open http://localhost:4200.

## Notes / next improvements

- Use a persistent, unique document ID and metadata (hotel/tenant ID, filename, page number).
- Add chunk overlap and a relevance threshold; return a safe "not found" response when no relevant context exists.
- Add authentication, RBAC, tenant isolation, upload size/type validation, and malware scanning.
- Do not let the LLM directly execute SQL or modify bookings. Implement allow-listed backend tools with authorization and confirmation.
- Add MySQL booking APIs separately; RAG is for unstructured documents, while SQL is for structured booking data.
- Never commit `.env`, API keys, uploaded documents, or the Chroma database.
