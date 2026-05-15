#!/usr/bin/env python3
"""
RAG agent: retrieves relevant vault notes, then asks Claude to answer using them.

This is a single-turn call (no tool_use loop) because retrieval happens before
Claude is invoked — the context is already assembled when messages.create() runs.

Usage:
    python vault_agent.py "your question here"
"""

import os
import sys

import anthropic
from dotenv import load_dotenv

from vault_search import search

MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """\
You are a helpful assistant with access to the user's personal knowledge base (Obsidian vault).

Rules:
- Answer using ONLY the retrieved notes provided in the context block.
- Be specific and cite note titles when you reference them.
- If the retrieved notes do not contain enough information, say so clearly.
  Do not supplement with general knowledge — the user needs to know when their vault is missing something.
- Keep answers concise and professional.
"""


def _format_context(hits: list[dict]) -> str:
    if not hits:
        return "No relevant notes were found in the vault for this question."
    parts = ["--- RETRIEVED NOTES ---"]
    for i, h in enumerate(hits, 1):
        parts.append(
            f'\n[Note {i}] title: "{h["title"]}" | file: {h["file_path"]} | relevance: {h["score"]}\n'
            f'{h["content_snippet"]}'
        )
    parts.append("\n--- END RETRIEVED NOTES ---")
    return "\n".join(parts)


def ask_claude(
    question: str,
    hits: list[dict],
    client: anthropic.Anthropic | None = None,
) -> str:
    """
    Given a question and pre-retrieved vault hits, call Claude and return its answer.
    Callable by CLI, Streamlit UI, and FastAPI routes.
    """
    if client is None:
        load_dotenv()
        key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
        if not key:
            raise ValueError("ANTHROPIC_API_KEY not set in .env")
        client = anthropic.Anthropic(api_key=key)

    user_message = f"{_format_context(hits)}\n\nQuestion: {question}"

    response = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    return next(
        (block.text for block in response.content if hasattr(block, "type") and block.type == "text"),
        "",
    )


def main() -> None:
    load_dotenv()

    if len(sys.argv) < 2:
        print("Usage: python vault_agent.py \"your question here\"")
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    print(f"Question: {question}\n")

    print("Searching vault...")
    hits = search(question, top_n=5)
    if hits:
        print(f"Retrieved {len(hits)} note(s):")
        for h in hits:
            print(f"  [{h['score']}] {h['title']}")
    else:
        print("  No matching notes found.")
    print()

    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        print("Error: ANTHROPIC_API_KEY not found in .env")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=key)
    print("Asking Claude...\n")

    answer = ask_claude(question, hits, client)
    print("Answer:\n")
    print(answer)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAborted.")
        sys.exit(0)
    except anthropic.AuthenticationError:
        print("Error: Invalid API key. Check your .env file.")
        sys.exit(1)
    except anthropic.APIConnectionError:
        print("Error: Cannot reach Anthropic API. Check your internet connection.")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
