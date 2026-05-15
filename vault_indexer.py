#!/usr/bin/env python3
"""
Builds a numpy vector index from an Obsidian vault.

Uses local sentence-transformers embeddings (all-MiniLM-L6-v2) via ONNX — no API key,
no token cost. Saves to a single .npz file instead of chromadb, which eliminates
an ONNX Runtime / chromadb thread-pool deadlock on Windows.

Usage:
    python vault_indexer.py
    python vault_indexer.py "C:/path/to/vault"
"""

import os
import re
import sys
from pathlib import Path

import frontmatter
import numpy as np
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from dotenv import load_dotenv

INDEX_FILE = Path.home() / ".vault_agent" / "vault_index.npz"
CHUNK_WORDS = 300


def chunk_text(text: str, max_words: int = CHUNK_WORDS) -> list[str]:
    paragraphs = [p.strip() for p in re.split(r"\n{2,}", text) if p.strip()]
    chunks: list[str] = []
    current: list[str] = []
    current_words = 0

    for para in paragraphs:
        para_words = len(para.split())
        if current_words + para_words > max_words and current:
            chunks.append("\n\n".join(current))
            current = []
            current_words = 0
        current.append(para)
        current_words += para_words

    if current:
        chunks.append("\n\n".join(current))

    return chunks if chunks else [text[:1500]]


def parse_note(path: Path) -> dict:
    try:
        post = frontmatter.load(str(path), encoding="utf-8")
        title = str(post.metadata.get("title", path.stem))
        raw_tags = post.metadata.get("tags", [])
        tags = ",".join(str(t) for t in raw_tags) if isinstance(raw_tags, list) else str(raw_tags)
        content = post.content
    except Exception:
        content = path.read_text(encoding="utf-8", errors="replace")
        title = path.stem
        tags = ""

    return {"title": title, "tags": tags, "content": content}


def build_index(vault_path: Path) -> int:
    INDEX_FILE.parent.mkdir(parents=True, exist_ok=True)

    md_files = [
        p for p in vault_path.rglob("*.md")
        if not any(part.startswith(".") for part in p.relative_to(vault_path).parts)
    ]

    print(f"Found {len(md_files)} markdown files in {vault_path}")
    print("Embedding model: all-MiniLM-L6-v2 via ONNX Runtime (local — no API calls)\n")

    embed_fn = DefaultEmbeddingFunction()

    all_embeddings = []
    all_documents = []
    all_file_paths = []
    all_titles = []
    all_tags = []

    for md_path in md_files:
        note = parse_note(md_path)
        chunks = chunk_text(note["content"])
        embeddings = embed_fn(chunks)

        for chunk, emb in zip(chunks, embeddings):
            all_embeddings.append(emb)
            all_documents.append(chunk)
            all_file_paths.append(str(md_path))
            all_titles.append(note["title"])
            all_tags.append(note["tags"])

        print(f"  indexed: {md_path.name}  ({len(chunks)} chunk{'s' if len(chunks) != 1 else ''})")

    np.savez_compressed(
        INDEX_FILE,
        embeddings=np.array(all_embeddings, dtype=np.float32),
        documents=np.array(all_documents),
        file_paths=np.array(all_file_paths),
        titles=np.array(all_titles),
        tags=np.array(all_tags),
    )

    total = len(all_embeddings)
    print(f"\nIndex written to {INDEX_FILE}  ({total} chunks)")
    return total


def main() -> None:
    load_dotenv()

    if len(sys.argv) > 1:
        vault_path = Path(sys.argv[1])
    else:
        env_path = os.environ.get("VAULT_PATH", "").strip()
        if not env_path:
            print("Error: provide vault path as argument or set VAULT_PATH in .env")
            sys.exit(1)
        vault_path = Path(env_path)

    if not vault_path.is_dir():
        print(f"Error: vault path not found: {vault_path}")
        sys.exit(1)

    print(f"Indexing vault: {vault_path}\n")
    total = build_index(vault_path)
    print(f"\nDone. {total} chunks indexed (zero API calls).")
    print('\nVerify: python vault_search.py "your search query"')


if __name__ == "__main__":
    main()
