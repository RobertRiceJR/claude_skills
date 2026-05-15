"use client";

import ReactMarkdown from "react-markdown";
import type { Hit } from "./HitsPanel";

interface Props {
  answer: string;
  hits: Hit[];
  loading: boolean;
  error: string | null;
}

export default function AnswerPanel({ answer, hits, loading, error }: Props) {
  return (
    <div className="panel">
      <div className="panel-header">
        <h2>Claude&apos;s Answer</h2>
        {answer && <span className="badge">grounded in vault</span>}
      </div>

      {loading && <div className="loading">Asking Claude...</div>}

      {!loading && error && <div className="error-msg">{error}</div>}

      {!loading && !error && !answer && (
        <div className="empty-state">
          Ask a question above to see Claude&apos;s answer grounded in your vault notes.
        </div>
      )}

      {!loading && !error && answer && (
        <>
          <div className="answer-body">
            <ReactMarkdown>{answer}</ReactMarkdown>
          </div>
          {hits.length > 0 && (
            <div className="sources-footer">
              Sources: {hits.map((h) => `"${h.title}"`).join(", ")}
            </div>
          )}
        </>
      )}
    </div>
  );
}
