import axios from "axios";

// Prefer Vite proxy in dev (relative /api) so EventSource streaming works cleanly.
const API_BASE = import.meta.env.VITE_API_URL || "";

const client = axios.create({
  baseURL: API_BASE,
  headers: { "Content-Type": "application/json" },
});

export async function createResearch(topic, depth = "standard") {
  const { data } = await client.post("/api/research", { topic, depth });
  return data;
}

export async function listResearch() {
  const { data } = await client.get("/api/research");
  return data;
}

export async function getResearch(id) {
  const { data } = await client.get(`/api/research/${id}`);
  return data;
}

export async function deleteResearch(id) {
  await client.delete(`/api/research/${id}`);
}

export function streamResearch(id, { onUpdate, onError } = {}) {
  const url = `${API_BASE}/api/research/${id}/stream`;
  const source = new EventSource(url);

  source.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      onUpdate?.(data);
      if (data.status === "completed" || data.status === "failed") {
        source.close();
      }
    } catch (err) {
      onError?.(err);
    }
  };

  source.onerror = (err) => {
    onError?.(err);
    // Keep open for transient network blips while still running;
    // browser will retry EventSource automatically.
  };

  return () => source.close();
}
