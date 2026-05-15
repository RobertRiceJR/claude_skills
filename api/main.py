"""
FastAPI backend: exposes vault search and Claude RAG as REST endpoints.

Wraps vault_search.py and vault_agent.py — no logic is duplicated here,
this file is purely the HTTP layer on top of the prototype functions.

Run:
    uvicorn api.main:app --reload --port 8000

Interactive API docs (auto-generated):
    http://localhost:8000/docs
"""

import os
import sys
from pathlib import Path

# Ensure the project root is importable (vault_* modules live there)
sys.path.insert(0, str(Path(__file__).parent.parent))

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from vault_agent import ask_claude
from vault_indexer import build_index
from vault_search import search as vault_search

load_dotenv()

app = FastAPI(title="Vault Agent API", version="1.0.0")

# Allow the Next.js dev server to call this API without CORS errors
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _get_client() -> anthropic.Anthropic:
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise HTTPException(status_code=500, detail="ANTHROPIC_API_KEY not configured in .env")
    return anthropic.Anthropic(api_key=key)


# ── Request / Response models ───────────────────────────────────────

class SearchRequest(BaseModel):
    query: str
    top_n: int = 5


class AskRequest(BaseModel):
    question: str
    top_n: int = 5


class HitResponse(BaseModel):
    title: str
    content_snippet: str
    file_path: str
    score: float


class SearchResponse(BaseModel):
    hits: list[HitResponse]


class AskResponse(BaseModel):
    answer: str
    hits: list[HitResponse]


class IndexResponse(BaseModel):
    message: str
    count: int


# ── Routes ─────────────────────────────────────────────────────────

@app.get("/health")
def health():
    """Liveness check — the Next.js frontend polls this on load."""
    return {"status": "ok"}


@app.post("/search", response_model=SearchResponse)
def search_vault(req: SearchRequest):
    """
    Search the vault index and return ranked note snippets.
    No Claude call — pure Lucene/Whoosh retrieval only.
    """
    try:
        hits = vault_search(req.query, top_n=req.top_n)
        return SearchResponse(hits=[HitResponse(**h) for h in hits])
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.post("/ask", response_model=AskResponse)
def ask_vault(req: AskRequest):
    """
    Full RAG pipeline: search vault → format context → ask Claude.
    Returns both the answer and the retrieved notes so the UI can show both panels.
    """
    try:
        hits = vault_search(req.question, top_n=req.top_n)
        client = _get_client()
        answer = ask_claude(req.question, hits, client)
        return AskResponse(answer=answer, hits=[HitResponse(**h) for h in hits])
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/index", response_model=IndexResponse)
def rebuild_index():
    """
    Rebuild the Whoosh index from the vault.
    Run this once at setup, then again whenever vault content changes.
    """
    vault_path_str = os.environ.get("VAULT_PATH", "").strip()
    if not vault_path_str:
        raise HTTPException(status_code=500, detail="VAULT_PATH not configured in .env")
    vault_path = Path(vault_path_str)
    if not vault_path.is_dir():
        raise HTTPException(status_code=400, detail=f"Vault path not found: {vault_path}")
    count = build_index(vault_path)
    return IndexResponse(message="Index rebuilt successfully", count=count)
