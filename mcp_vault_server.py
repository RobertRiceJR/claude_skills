"""
MCP server: exposes vault semantic search as a tool Claude Code can call.

Wired into .claude/settings.local.json but NOT auto-allowed — Claude will
prompt before each use so you control exactly when it runs.

No Claude API calls happen inside this file.
Searching uses local embeddings (zero token cost).

How it runs:
    Claude Code starts this automatically via stdio when the MCP server is needed.
    You don't run it manually.

To test it manually:
    python mcp_vault_server.py
    (then send JSON-RPC over stdin — or just rely on Claude Code's MCP client)
"""

from mcp.server.fastmcp import FastMCP

from vault_search import search

mcp = FastMCP("vault-search")


@mcp.tool()
def search_vault(query: str, top_n: int = 5) -> str:
    """
    Search the Obsidian vault using semantic (vector) search.

    Returns the most relevant note excerpts for a given query.
    Uses local embeddings — no API calls, no token cost.

    Args:
        query: What to search for (natural language, not just keywords)
        top_n: Number of notes to return (default 5, max 10)
    """
    try:
        hits = search(query, top_n=min(top_n, 10))
    except FileNotFoundError:
        return (
            "Vault index not found. Run `python vault_indexer.py` first "
            "to build the Chroma index from your Obsidian vault."
        )

    if not hits:
        return f'No matching notes found for: "{query}"'

    lines = [f'Search results for: "{query}"\n']
    for i, h in enumerate(hits, 1):
        lines.append(
            f"[{i}] {h['title']} (similarity: {h['score']})\n"
            f"    file: {h['file_path']}\n"
            f"    {h['content_snippet'][:300]}\n"
        )

    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run()
