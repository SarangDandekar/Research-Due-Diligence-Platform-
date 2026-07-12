# Research & Due Diligence Platform

A multi-agent research system that decomposes topics, gathers web evidence, verifies findings, and produces cited due diligence reports.

**Stack:** React · FastAPI · PostgreSQL · LangGraph · CrewAI · Tavily · MCP

## Architecture

```
User (React UI)
      │
      ▼
FastAPI Backend ──────► PostgreSQL (sessions, sources, reports)
      │
      ▼
LangGraph Workflow
      │
      ├── Planner Agent (CrewAI)     → sub-questions
      ├── Web Researcher (CrewAI)  → Tavily search
      ├── Fact Checker (CrewAI)    → cross-validation
      └── Report Writer (CrewAI)   → final report
      │
      ▼
MCP Server (port 8001) — exposes search & status tools
```

## Agents

| Agent | Role |
|-------|------|
| **Planner** | Breaks topic into focused sub-questions |
| **Web Researcher** | Gathers sources via Tavily |
| **Fact Checker** | Cross-validates claims across sources |
| **Analyst** | Synthesizes strategic insights |
| **Report Writer** | Produces executive-ready report |

## Quick Start

### 1. Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 16 (or use Docker)
- [OpenAI API key](https://platform.openai.com)
- [Tavily API key](https://tavily.com)

### 2. Environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Run with Docker (recommended)

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- MCP Server: http://localhost:8001
- API docs: http://localhost:8000/docs

### 4. Run locally (without Docker)

#### Windows (PowerShell)

PowerShell 5.1 does **not** support `&&`. Use the included scripts instead:

```powershell
# One-time setup (use .cmd if scripts are blocked by execution policy)
.\setup.cmd

# Edit .env with your API keys, then open 3 separate terminals:
.\start-backend.cmd
.\start-mcp.cmd
.\start-frontend.cmd
```

If you see *"running scripts is disabled on this system"*, either use the `.cmd` files above or run:
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1
```

Or run commands manually (one per line):

```powershell
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

```powershell
cd mcp_server
$env:PYTHONPATH = "..\backend"
python -m uvicorn server:mcp_app --reload --port 8001
```

```powershell
cd frontend
npm install
npm run dev
```

> **Note:** CrewAI requires Python 3.10–3.13. The project uses LangChain role-based agents by default (works on Python 3.14). SQLite is the default database — no PostgreSQL install needed for local dev.

#### Linux / macOS

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**MCP Server:**
```bash
cd mcp_server
PYTHONPATH=../backend uvicorn server:mcp_app --reload --port 8001
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/research` | Start new research |
| GET | `/api/research` | List research sessions |
| GET | `/api/research/{id}` | Get session details |
| DELETE | `/api/research/{id}` | Delete session |

## MCP Tools

The MCP server at `http://localhost:8001` exposes:

- `POST /tools/search_web` — Tavily web search
- `GET /tools/research_status/{id}` — Session status
- `GET /tools/list_research` — Recent sessions
- `GET /tools` — Tool catalog

Configure in Cursor via `mcp_server/mcp.json`.

## Resume Talking Points

- Designed a **multi-agent pipeline** with LangGraph orchestration and CrewAI role-based agents
- Integrated **Tavily** for real-time web research with source citation tracking
- Persisted full audit trail in **PostgreSQL** (agent steps, sources, reports)
- Built **React + FastAPI** full-stack with real-time status polling
- Exposed research tools via **MCP server** for external agent integration

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routes
│   │   ├── agents/       # CrewAI agent definitions
│   │   ├── graph/        # LangGraph workflow
│   │   ├── models/       # SQLAlchemy + Pydantic schemas
│   │   ├── services/     # Tavily, MCP, research pipeline
│   │   └── main.py
│   └── requirements.txt
├── frontend/             # React + Vite UI
├── mcp_server/           # MCP-compatible tool server
├── docker-compose.yml
└── .env.example
```

## License

MIT
