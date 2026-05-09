# Hybrid RAG Chatbot

A document-grounded chatbot that retrieves with BM25 + dense embeddings, generates with `gpt-4o-mini`, and cites its sources.

## Stack

- Backend: FastAPI + LangChain + Chroma
- Frontend: React + Vite
- Retrieval: BM25 + OpenAI embeddings ensemble
- Optional legacy UI: Streamlit

## Project layout

```text
api.py            # FastAPI backend for the React app
app.py            # Streamlit chat UI
ingest.py         # Builds the vector index from ./docs
rag_core.py       # Shared retrieval + generation chain
frontend/         # React frontend
chroma_db/        # Generated vector DB
```

## Setup

```bash
pip install -r requirements.txt
copy .env.example .env
```

Add your `OPENAI_API_KEY` to `.env`.

## Build the index

```bash
mkdir docs
python ingest.py ./docs
```

Put your `.pdf`, `.md`, or `.txt` files inside `docs/` before running ingestion.

## Run the backend

```bash
uvicorn api:app --reload
```

API endpoints:

- `GET http://127.0.0.1:8000/api/health`
- `POST http://127.0.0.1:8000/api/chat`

## Run the frontend

```bash
cd frontend
copy .env.example .env
npm install
npm run dev
```

Frontend default URL:

```text
http://127.0.0.1:5173
```

## Optional Streamlit UI

```bash
streamlit run app.py
```
