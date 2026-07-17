import { useEffect, useState } from "react";
import { getResearch, streamResearch } from "../api/client";

const STATUS_STEPS = ["pending", "planning", "researching", "verifying", "synthesizing", "completed"];
const ACTIVE_STATUSES = new Set(["pending", "planning", "researching", "verifying", "synthesizing"]);

export function ResearchDetail({ researchId }) {
  const [research, setResearch] = useState(null);
  const [loading, setLoading] = useState(false);
  const [streamStatus, setStreamStatus] = useState("");

  useEffect(() => {
    if (!researchId) {
      setResearch(null);
      setStreamStatus("");
      return;
    }

    let cancelled = false;
    let closeStream = null;

    const start = async () => {
      setLoading(true);
      setStreamStatus("Connecting...");
      try {
        const data = await getResearch(researchId);
        if (cancelled) return;
        setResearch(data);

        if (!ACTIVE_STATUSES.has(data.status)) {
          setStreamStatus("");
          return;
        }

        setStreamStatus(`Live: ${data.status}`);
        closeStream = streamResearch(researchId, {
          onUpdate: (update) => {
            if (cancelled) return;
            setResearch(update);
            setStreamStatus(
              update.status === "completed" || update.status === "failed"
                ? ""
                : `Live: ${update.status}`
            );
          },
          onError: () => {
            if (!cancelled) setStreamStatus("Reconnecting...");
          },
        });
      } catch {
        if (!cancelled) setStreamStatus("");
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    start();

    return () => {
      cancelled = true;
      if (closeStream) closeStream();
    };
  }, [researchId]);

  if (!researchId) {
    return (
      <div className="card detail-card empty">
        <p>Select a research session or start a new one.</p>
      </div>
    );
  }

  if (loading && !research) {
    return (
      <div className="card detail-card">
        <p className="muted">Loading research...</p>
      </div>
    );
  }

  if (!research) return null;

  const currentStep = STATUS_STEPS.indexOf(research.status);

  return (
    <div className="card detail-card">
      <header className="detail-header">
        <h2>{research.topic}</h2>
        <div className="detail-status">
          <span className={`status status-${research.status}`}>{research.status}</span>
          {streamStatus && <span className="stream-badge">{streamStatus}</span>}
        </div>
      </header>

      <div className="pipeline">
        {STATUS_STEPS.filter((s) => s !== "pending").map((step, i) => (
          <div
            key={step}
            className={`pipeline-step ${currentStep > i + 1 ? "done" : ""} ${research.status === step ? "active" : ""}`}
          >
            {step}
          </div>
        ))}
      </div>

      {ACTIVE_STATUSES.has(research.status) && (
        <p className="muted live-hint">
          Streaming agent progress as each step finishes...
        </p>
      )}

      {research.sub_questions?.length > 0 && (
        <section>
          <h3>Sub-Questions</h3>
          <ol>
            {research.sub_questions.map((sq, i) => (
              <li key={i}>{sq.question}</li>
            ))}
          </ol>
        </section>
      )}

      {research.agent_steps?.length > 0 && (
        <section>
          <h3>Agent Activity</h3>
          <div className="agent-steps">
            {research.agent_steps.map((step, i) => (
              <div key={i} className="agent-step">
                <strong>{step.agent_name}</strong>
                <span>{step.action}</span>
                <p>
                  {step.output.slice(0, 300)}
                  {step.output.length > 300 ? "..." : ""}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {research.sources?.length > 0 && (
        <section>
          <h3>Sources ({research.sources.length})</h3>
          <ul className="sources">
            {research.sources.map((src, i) => (
              <li key={i}>
                <a href={src.url} target="_blank" rel="noopener noreferrer">
                  {src.title || src.url}
                </a>
                <p>{src.snippet}</p>
              </li>
            ))}
          </ul>
        </section>
      )}

      {research.report && (
        <section>
          <h3>Final Report</h3>
          <div className="report">{research.report}</div>
        </section>
      )}

      {research.status === "failed" && (
        <p className="error">
          {research.error_message?.includes("invalid_api_key") ||
          research.error_message?.includes("Incorrect API key")
            ? "Invalid OpenAI API key. Edit .env with your real OPENAI_API_KEY, restart the backend, and try again."
            : research.error_message || "Research failed. Check backend logs for details."}
        </p>
      )}
    </div>
  );
}
