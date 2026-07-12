import axios from "axios";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

const client = axios.create({
  baseURL: API_BASE,
  headers: { "Content-Type": "application/json" },
});

export interface ResearchSession {
  id: number;
  topic: string;
  status: string;
  depth: string;
  sub_questions: { question: string; priority: number }[];
  sources: { title: string; url: string; snippet: string; relevance_score?: number }[];
  report: string | null;
  agent_steps: { agent_name: string; action: string; output: string }[];
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface ResearchListItem {
  id: number;
  topic: string;
  status: string;
  depth: string;
  created_at: string;
}

export async function createResearch(topic: string, depth: string = "standard") {
  const { data } = await client.post<ResearchSession>("/api/research", { topic, depth });
  return data;
}

export async function listResearch() {
  const { data } = await client.get<ResearchListItem[]>("/api/research");
  return data;
}

export async function getResearch(id: number) {
  const { data } = await client.get<ResearchSession>(`/api/research/${id}`);
  return data;
}

export async function deleteResearch(id: number) {
  await client.delete(`/api/research/${id}`);
}
