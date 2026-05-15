"use client";

import { useState } from "react";
import AnswerPanel from "@/components/AnswerPanel";
import HitsPanel, { type Hit } from "@/components/HitsPanel";

interface AskResponse {
  answer: string;
  hits: Hit[];
}

export default function HomePage() {
  const [query, setQuery] = useState("");
  const [hits, setHits] = useState<Hit[]>([]);
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasSearched, setHasSearched] = useState(false);

  async function handleSearch() {
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    setHasSearched(true);

    try {
      const res = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: query.trim() }),
      });

      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail ?? `API error ${res.status}`);
      }

      const data: AskResponse = await res.json();
      setHits(data.hits);
      setAnswer(data.answer);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
      setHits([]);
      setAnswer("");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="shell">
      <header>
        <h1>Vault Agent</h1>
        <span>Obsidian vault → Lucene/Whoosh index → Claude RAG</span>
      </header>

      <div className="main">
        <div className="search-row">
          <input
            type="text"
            placeholder="Ask your vault a question…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            disabled={loading}
          />
          <button onClick={handleSearch} disabled={loading || !query.trim()}>
            {loading ? "Searching…" : "Ask"}
          </button>
        </div>

        {hasSearched && (
          <div className="panels">
            <HitsPanel hits={hits} loading={loading} />
            <AnswerPanel answer={answer} hits={hits} loading={loading} error={error} />
          </div>
        )}
      </div>
    </div>
  );
}
