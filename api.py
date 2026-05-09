"""
FastAPI backend for the hybrid RAG chatbot.
"""

from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from rag_core import PERSIST_DIR, build_chain


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str


app = FastAPI(title="Hybrid RAG Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def get_chain():
    return build_chain()


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "indexReady": Path(PERSIST_DIR).exists(),
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    if not Path(PERSIST_DIR).exists():
        raise HTTPException(
            status_code=400,
            detail="Vector index not found. Run `python ingest.py ./docs` first.",
        )

    answer = get_chain().invoke(payload.message.strip())
    return ChatResponse(answer=answer)
