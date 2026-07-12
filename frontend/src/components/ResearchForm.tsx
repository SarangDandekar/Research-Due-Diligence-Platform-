import { useEffect, useState } from "react";
import { createResearch, listResearch, ResearchListItem } from "../api/client";

interface NewResearchFormProps {
  onCreated: (id: number) => void;
}

export function NewResearchForm({ onCreated }: NewResearchFormProps) {
  const [topic, setTopic] = useState("");
  const [depth, setDepth] = useState("standard");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!topic.trim()) return;
    setLoading(true);
    setError("");
    try {
      const session = await createResearch(topic.trim(), depth);
      onCreated(session.id);
      setTopic("");
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to start research");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className="card form-card" onSubmit={handleSubmit}>
      <h2>Start New Research</h2>
      <label>
        Research Topic
        <input
          type="text"
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          placeholder="e.g. Tesla's AI strategy and competitive positioning"
          required
        />
      </label>
      <label>
        Depth
        <select value={depth} onChange={(e) => setDepth(e.target.value)}>
          <option value="quick">Quick (3 questions)</option>
          <option value="standard">Standard (5 questions)</option>
          <option value="deep">Deep (8 questions)</option>
        </select>
      </label>
      {error && <p className="error">{error}</p>}
      <button type="submit" disabled={loading}>
        {loading ? "Starting..." : "Start Research"}
      </button>
    </form>
  );
}

interface ResearchListProps {
  selectedId: number | null;
  onSelect: (id: number) => void;
  refreshKey: number;
}

export function ResearchList({ selectedId, onSelect, refreshKey }: ResearchListProps) {
  const [items, setItems] = useState<ResearchListItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    const fetchList = async () => {
      try {
        const data = await listResearch();
        if (!cancelled) setItems(data);
      } finally {
        if (!cancelled) setLoading(false);
      }
    };
    fetchList();
    const interval = setInterval(fetchList, 5000);
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, [refreshKey]);

  return (
    <div className="card list-card">
      <h2>Research History</h2>
      {loading && <p className="muted">Loading...</p>}
      {!loading && items.length === 0 && <p className="muted">No research yet.</p>}
      <ul className="research-list">
        {items.map((item) => (
          <li
            key={item.id}
            className={selectedId === item.id ? "selected" : ""}
            onClick={() => onSelect(item.id)}
          >
            <span className="topic">{item.topic}</span>
            <span className={`status status-${item.status}`}>{item.status}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
