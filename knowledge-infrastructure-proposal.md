# Knowledge Infrastructure Stack — Technical Proposal

## What This Is

A retrieval-augmented generation (RAG) pipeline that centralizes team knowledge into a single indexed source of truth, making it queryable by Claude across three access patterns: a developer/QE workflow tool (Claude Code + MCP), a product-facing web interface, and a REST API for programmatic access.

---

## Stack Breakdown

| Layer | Technology | Why This Choice | Alternative Considered |
|---|---|---|---|
| **Knowledge Source** | Obsidian Vault (markdown) | Plain text files — no proprietary format, git-versionable, works with any editor, team already owns the tooling | Confluence, Notion — vendor lock-in, no local-first option |
| **Embeddings** | `all-MiniLM-L6-v2` via ONNX Runtime | Runs entirely local — zero API cost, zero data egress, no rate limits, 22MB model cached after first run | OpenAI embeddings — external API call per document, ongoing cost, data leaves network |
| **Vector Index** | ChromaDB | Embedded database, no server to operate, metadata filtering, cosine similarity, persistence built-in — runs as a Python library | Pinecone — SaaS, data leaves org; pgvector — requires Postgres; Weaviate — heavy ops overhead |
| **Retrieval Layer** | Python (`vault_search.py`) | Thin module, no framework overhead, directly callable by MCP server, API, or CLI — single responsibility | None — this layer is the critical bridge between index and LLM |
| **LLM** | Claude API (Anthropic SDK) | Best-in-class instruction following, large context window (200k tokens), tool use, enterprise agreements available | GPT-4 — viable swap, same pattern; local LLMs — quality gap for complex reasoning |
| **Developer/QE Access** | MCP Server (stdio → HTTP) | Native Claude Code integration, no separate UI needed, bidirectional (read + write to vault), scales to HTTP transport for team-wide access | Custom CLI — no Claude integration; web app — overhead for technical users |
| **Product API** | FastAPI | Auto-generated OpenAPI docs, async, type-safe request/response models, wraps existing Python functions with zero duplication | Flask — less type safety; Django — too heavy; Express — different language from backend |
| **Product UI** | Next.js (TypeScript) | App Router, server-side API routes keep keys server-side, same language as existing Playwright test infrastructure, testable with existing Playwright suite | Streamlit — not production-grade; Retool — no-code ceiling hit quickly |
| **Vault Structure** | Domain folders + YAML frontmatter | Folder = domain scope (Glob-friendly), frontmatter = filterable metadata (Grep-friendly), enables native Claude Code retrieval without index at small scale | Flat structure — no scoping; tags-only — no hierarchy |

---

## Scalability

| Dimension | Current State | Scale Path | Trigger to Upgrade |
|---|---|---|---|
| **Vault size** | Small, native Claude Code retrieval sufficient | Chroma index + MCP at 150+ files; metadata filtering + domain scoping at 500+ | Grep returning too many results to be useful |
| **Team access** | Single user, local MCP (stdio) | MCP HTTP/SSE transport, shared instance, auth layer | Second person needs retrieval access |
| **Embedding throughput** | Sequential, single-threaded indexer | Batch upsert, parallel chunking, scheduled re-index via CI | Index rebuild taking > 5 minutes |
| **Vector index** | ChromaDB local file | ChromaDB distributed mode → migrate to Weaviate or Pinecone for multi-node | Query latency > 500ms at scale |
| **LLM layer** | Direct API call per request | Prompt caching (Anthropic API feature) reduces token cost on repeated context; streaming for UX | Cost or latency becomes visible |
| **Product UI** | Single Next.js app | Auth (NextAuth), multi-tenancy, usage analytics | Multiple teams or external users |
| **Data freshness** | Manual re-index | Git hook on vault repo triggers re-index on commit | Stale results causing wrong answers |

---

## Portability

| Property | Detail |
|---|---|
| **No proprietary data format** | Vault is markdown files. The entire knowledge base is portable to any system at any time. |
| **LLM-agnostic retrieval layer** | `vault_search.py` returns plain Python dicts. Swap Claude for any LLM API by changing one function call in `vault_agent.py`. |
| **Index is a derived artifact** | `chroma_db/` is built from source files. Lose it, rebuild it. No data is locked in the index. |
| **Runs anywhere Python runs** | No cloud dependency for indexing or retrieval. Air-gapped environments work with local embeddings. |
| **MCP is an open standard** | Anthropic open-sourced MCP. Other LLM tooling is adopting it. Not an Anthropic-only pattern. |
| **Frontend is standard Next.js** | No custom framework, no proprietary component library. Any React developer can pick it up. |
| **API contract is OpenAPI** | FastAPI auto-generates the spec. Any consumer — internal or external — can integrate against it. |

---

## Security Considerations

| Concern | How This Stack Handles It |
|---|---|
| **Data egress** | Embeddings computed locally. Vault content never leaves the network unless Claude API is called. |
| **API key exposure** | Keys live in `.env`, never in code. Next.js API routes proxy to FastAPI — keys never reach the browser. |
| **Vault access control** | Controlled at the file system / git repo level — same controls the team already has on code. |
| **MCP permissions** | Not auto-allowed. Claude prompts before every tool call. Team controls what it executes. |
| **LLM outputs** | Grounded in vault content only. System prompt instructs Claude not to supplement with general knowledge — reduces hallucination surface. |

---

## Retrieval: MCP vs Native Claude Code

A key architectural decision is how Devs and QE access the knowledge base. The answer depends on vault size and tagging discipline.

### With well-tagged vault notes (YAML frontmatter on every file)

Claude Code can retrieve natively using Glob + Grep + Read — no MCP server, no index required:

```
"Get me everything about party merging"
→ Glob vault/party/**/*.md         (domain scope via folder)
→ Grep "type: process"             (filter by note type)
→ Read matching files in full

"Query for random party with opportunity, no brokers"
→ Grep "entities:.*opportunity" vault/party/**/*.md
→ Read the SQL query file directly
```

### When MCP + Chroma adds value

| Vault size | Recommended approach |
|---|---|
| Up to ~150 files | Native Claude Code with good tags — skip MCP |
| 150–500 files | MCP starts earning its place — grep noise increases |
| 500+ files | MCP + Chroma required — ranking and filtering are not optional |

The semantic search gap (terminology mismatches like "introducing party" vs "broker") is the other trigger for MCP regardless of size.

---

## Three-Team Access Pattern

```
                    OBSIDIAN VAULT
              (single source of truth)
                        |
                  CHROMA INDEX
                        |
          +-------------+-------------+
          |             |             |
       Web App        MCP Server    CLI / API
      (Product)     (QE + Devs)   (Developers)
```

| Team | Access Point | What They Get |
|---|---|---|
| **QE / Automation** | MCP Server in Claude Code | Context-aware test writing, vault writes after test runs, domain-scoped retrieval mid-workflow |
| **Developers** | MCP Server in Claude Code | Architecture docs, data models, SQL queries, runbooks surfaced automatically by task |
| **Product** | Next.js web app → FastAPI | Self-service question answering grounded in team knowledge, no Claude Code required |

---

## Adoption Path

Each phase delivers value independently. No throwaway work between phases.

```
Phase 1 — Zero infrastructure
  Obsidian vault + CLAUDE.md + Claude Code
  → Devs and QE get context-aware Claude immediately
  → No servers, no index, no cost beyond Claude API
  → Can be running today

Phase 2 — Add the index
  vault_indexer.py + vault_search.py + MCP server
  → Semantic search, domain filtering, relevance ranking
  → Vault grows past 150 files without degrading retrieval quality

Phase 3 — Add the API + UI
  FastAPI + Next.js
  → Product team gets self-service access
  → No Claude Code required for non-technical users

Phase 4 — Operationalize
  Git hook triggers re-index on vault commits
  MCP moves to HTTP transport for team-wide access
  Auth layer added to FastAPI
  → Runs as internal infrastructure, not a local tool
```

---

## The One Honest Trade-off

The retrieval quality is bounded by what is in the vault. This stack surfaces knowledge that exists — it does not create knowledge. If team documentation discipline is low, results will reflect that.

The strongest argument for this stack is also an argument for investing in documentation as a team practice, not just tooling. A well-tagged, well-maintained vault with 200 notes outperforms a poorly maintained one with 2,000.

---

*Built and validated as a working prototype. Stack is operational end-to-end.*
