import { useState } from "react";
import { NewResearchForm, ResearchList } from "./components/ResearchForm";
import { ResearchDetail } from "./components/ResearchDetail";
import "./App.css";

function App() {
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);

  const handleCreated = (id: number) => {
    setSelectedId(id);
    setRefreshKey((k) => k + 1);
  };

  return (
    <div className="app">
      <header className="app-header">
        <div>
          <h1>Research & Due Diligence Platform</h1>
          <p>Multi-agent research powered by LangGraph, CrewAI, Tavily & MCP</p>
        </div>
      </header>

      <main className="app-main">
        <aside className="sidebar">
          <NewResearchForm onCreated={handleCreated} />
          <ResearchList
            selectedId={selectedId}
            onSelect={setSelectedId}
            refreshKey={refreshKey}
          />
        </aside>
        <section className="content">
          <ResearchDetail researchId={selectedId} />
        </section>
      </main>
    </div>
  );
}

export default App;
