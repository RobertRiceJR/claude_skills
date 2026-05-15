import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

"""
Retrieval layer: semantic search over a numpy vector index.

No chromadb at query time — loads a .npz file and computes cosine similarity
with numpy directly. This avoids the ONNX Runtime / chromadb thread-pool
deadlock on Windows.

Usage (standalone test — no tokens):
    python vault_search.py "your search query"
"""

import sys
from pathlib import Path

import numpy as np
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

INDEX_FILE = Path.home() / ".vault_agent" / "vault_index.npz"

_embed_fn = DefaultEmbeddingFunction()


def search(query: str, top_n: int = 5) -> list[dict]:
    """
    Semantic search: returns top_n unique notes ranked by cosine similarity.

    Returns list of dicts:
        title           (str)   — note title
        content_snippet (str)   — the matching chunk text
        file_path       (str)   — path to the .md file
        score           (float) — cosine similarity 0.0–1.0
    """
    if not INDEX_FILE.exists():
        raise FileNotFoundError(
            f"Index not found at '{INDEX_FILE}'. Run vault_indexer.py first."
        )

    data = np.load(INDEX_FILE, allow_pickle=False)
    embeddings = data["embeddings"]       # (N, 384)
    documents  = data["documents"]
    file_paths = data["file_paths"]
    titles     = data["titles"]

    query_emb = np.array(_embed_fn([query])[0], dtype=np.float32)

    # cosine similarity
    norms = np.linalg.norm(embeddings, axis=1)
    query_norm = np.linalg.norm(query_emb)
    similarities = (embeddings @ query_emb) / (norms * query_norm + 1e-10)

    top_indices = np.argsort(similarities)[::-1]

    # de-duplicate: one result per file, best chunk wins
    seen: dict[str, dict] = {}
    for i in top_indices:
        fp = str(file_paths[i])
        score = round(float(similarities[i]), 3)
        if fp not in seen or score > seen[fp]["score"]:
            seen[fp] = {
                "title": str(titles[i]),
                "content_snippet": str(documents[i]),
                "file_path": fp,
                "score": score,
            }
        if len(seen) >= top_n:
            break

    return sorted(seen.values(), key=lambda x: x["score"], reverse=True)


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "test"
    print(f'Searching for: "{query}"\n')
    try:
        hits = search(query)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)

    if not hits:
        print("No results. Check that the index was built and the query matches content.")
    for h in hits:
        print(f"[similarity {h['score']}] {h['title']}")
        print(f"  file: {h['file_path']}")
        print(f"  {h['content_snippet'][:120]}...\n")
