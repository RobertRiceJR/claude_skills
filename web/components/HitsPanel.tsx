"use client";

export interface Hit {
  title: string;
  content_snippet: string;
  file_path: string;
  score: number;
}

interface Props {
  hits: Hit[];
  loading: boolean;
}

export default function HitsPanel({ hits, loading }: Props) {
  return (
    <div className="panel">
      <div className="panel-header">
        <h2>Vault Hits</h2>
        {hits.length > 0 && <span className="badge">{hits.length} retrieved</span>}
      </div>

      {loading && <div className="loading">Searching index...</div>}

      {!loading && hits.length === 0 && (
        <div className="empty-state">
          No matching notes found.
          <br />
          Try a different query or rebuild the index.
        </div>
      )}

      {!loading && hits.length > 0 && (
        <div className="panel-body">
          {hits.map((h, i) => (
            <div key={i} className="hit-card">
              <div className="hit-title">{h.title}</div>
              <div className="hit-meta">
                <span className="score-badge">score {h.score}</span>
                <span className="hit-path" title={h.file_path}>
                  {h.file_path.split(/[\\/]/).pop()}
                </span>
              </div>
              <div className="hit-snippet">{h.content_snippet.slice(0, 280)}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
