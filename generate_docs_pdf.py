"""Generate interview-ready project documentation PDF."""

from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUTPUT = Path(__file__).resolve().parent / "Project_Documentation_Interview_Guide.pdf"

PRIMARY = HexColor("#0f172a")
ACCENT = HexColor("#1d4ed8")
LIGHT = HexColor("#f1f5f9")
MUTED = HexColor("#475569")
BORDER = HexColor("#cbd5e1")


def build_styles():
    base = getSampleStyleSheet()
    styles = {
        "cover_title": ParagraphStyle(
            "cover_title",
            parent=base["Title"],
            fontSize=22,
            leading=28,
            textColor=PRIMARY,
            alignment=TA_CENTER,
            spaceAfter=12,
            fontName="Helvetica-Bold",
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            parent=base["Normal"],
            fontSize=12,
            leading=16,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceAfter=8,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontSize=16,
            leading=20,
            textColor=PRIMARY,
            spaceBefore=16,
            spaceAfter=8,
            fontName="Helvetica-Bold",
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontSize=13,
            leading=17,
            textColor=ACCENT,
            spaceBefore=12,
            spaceAfter=6,
            fontName="Helvetica-Bold",
        ),
        "h3": ParagraphStyle(
            "h3",
            parent=base["Heading3"],
            fontSize=11,
            leading=14,
            textColor=PRIMARY,
            spaceBefore=8,
            spaceAfter=4,
            fontName="Helvetica-Bold",
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["Normal"],
            fontSize=9.5,
            leading=13,
            textColor=PRIMARY,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            parent=base["Normal"],
            fontSize=9.5,
            leading=13,
            textColor=PRIMARY,
            leftIndent=8,
            spaceAfter=2,
        ),
        "code": ParagraphStyle(
            "code",
            parent=base["Code"],
            fontSize=7.5,
            leading=10,
            textColor=PRIMARY,
            backColor=LIGHT,
            leftIndent=4,
            rightIndent=4,
            spaceBefore=4,
            spaceAfter=8,
            fontName="Courier",
        ),
        "qa_q": ParagraphStyle(
            "qa_q",
            parent=base["Normal"],
            fontSize=9.5,
            leading=13,
            textColor=ACCENT,
            fontName="Helvetica-Bold",
            spaceBefore=8,
            spaceAfter=2,
        ),
        "qa_a": ParagraphStyle(
            "qa_a",
            parent=base["Normal"],
            fontSize=9.5,
            leading=13,
            textColor=PRIMARY,
            alignment=TA_JUSTIFY,
            spaceAfter=4,
        ),
        "footer": ParagraphStyle(
            "footer",
            parent=base["Normal"],
            fontSize=8,
            textColor=MUTED,
            alignment=TA_CENTER,
        ),
    }
    return styles


def bullets(items, style):
    return ListFlowable(
        [ListItem(Paragraph(i, style), leftIndent=12, bulletColor=ACCENT) for i in items],
        bulletType="bullet",
        start="•",
        leftIndent=15,
        bulletFontSize=9,
    )


def section_table(rows, col_widths):
    data = [[Paragraph(c, ParagraphStyle("th", fontSize=8.5, fontName="Helvetica-Bold", textColor=white, leading=11))
             if r == 0 else Paragraph(c, ParagraphStyle("td", fontSize=8, leading=11, textColor=PRIMARY))
             for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
                ("TEXTCOLOR", (0, 0), (-1, 0), white),
                ("BACKGROUND", (0, 1), (-1, -1), LIGHT),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, LIGHT]),
            ]
        )
    )
    return t


def add_header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(0.7 * inch, A4[1] - 0.55 * inch, A4[0] - 0.7 * inch, A4[1] - 0.55 * inch)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.7 * inch, A4[1] - 0.45 * inch, "Research & Due Diligence Platform — Interview Documentation")
    canvas.line(0.7 * inch, 0.55 * inch, A4[0] - 0.7 * inch, 0.55 * inch)
    canvas.drawCentredString(A4[0] / 2, 0.38 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build():
    styles = build_styles()
    story = []

    # COVER
    story.append(Spacer(1, 1.6 * inch))
    story.append(Paragraph("Research & Due Diligence Platform", styles["cover_title"]))
    story.append(Paragraph("Multi-Agent Research System", styles["cover_sub"]))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("Complete Project Documentation", styles["cover_sub"]))
    story.append(Paragraph("Architecture • Tech Stack • Working Flow • Interview Q&A", styles["cover_sub"]))
    story.append(Spacer(1, 0.5 * inch))
    story.append(
        Paragraph(
            "Stack: React.js · FastAPI · LangGraph · CrewAI · Tavily · MCP · SQLAlchemy · PostgreSQL/SQLite",
            styles["cover_sub"],
        )
    )
    story.append(Spacer(1, 0.8 * inch))
    story.append(Paragraph("Interview Preparation Guide", styles["cover_sub"]))
    story.append(Paragraph("Prepared for explaining end-to-end system design and component responsibilities", styles["cover_sub"]))
    story.append(PageBreak())

    # 1. PROJECT OVERVIEW
    story.append(Paragraph("1. Project Overview", styles["h1"]))
    story.append(
        Paragraph(
            "This project is a <b>Multi-Agent Research & Due Diligence Platform</b>. "
            "A user enters a research topic (for example: company strategy, market analysis, competitor review). "
            "The system automatically plans research questions, searches the web, verifies facts, synthesizes insights, "
            "and generates a professional cited report.",
            styles["body"],
        )
    )
    story.append(Paragraph("Problem it solves", styles["h2"]))
    story.append(
        bullets(
            [
                "Manual due diligence is slow and inconsistent.",
                "Single-LLM prompts often miss structure, citations, and verification.",
                "This system uses specialized agents with a controlled workflow for better quality and auditability.",
            ],
            styles["bullet"],
        )
    )
    story.append(Paragraph("High-level outcome", styles["h2"]))
    story.append(
        bullets(
            [
                "Sub-questions generated from the topic (planning).",
                "Web sources collected via Tavily.",
                "Findings cross-checked by a Fact Checker agent.",
                "Final markdown due-diligence report with citations.",
                "Live progress streaming to the React UI while work is running.",
            ],
            styles["bullet"],
        )
    )

    # 2. ARCHITECTURE
    story.append(Paragraph("2. System Architecture", styles["h1"]))
    story.append(
        Paragraph(
            "The system follows a layered full-stack architecture with clear separation of concerns: "
            "UI layer, API layer, orchestration layer, agent layer, tool layer, and persistence layer.",
            styles["body"],
        )
    )
    arch = """
User (React UI)
      |
      v
FastAPI Backend  ---- REST + SSE Streaming
      |
      +----> Database (SQLite local / PostgreSQL Docker)
      |
      v
LangGraph Workflow (state machine / pipeline)
      |
      +-- plan        -> CrewAI Planner Agent
      +-- research    -> CrewAI Researcher + Tavily
      +-- verify      -> CrewAI Fact Checker
      +-- synthesize  -> CrewAI Analyst + Report Writer
      |
      v
MCP Server (optional tool gateway for external clients)
"""
    story.append(Preformatted(arch.strip("\n"), styles["code"]))
    story.append(Paragraph("Why this architecture? (Interview answer)", styles["h2"]))
    story.append(
        Paragraph(
            "We separate <b>orchestration</b> (LangGraph) from <b>agent roles</b> (CrewAI) and from <b>tools</b> (Tavily/MCP). "
            "This makes the pipeline deterministic and debuggable: each stage has one responsibility, state is persisted, "
            "and the UI can show live progress. FastAPI remains a thin control plane — it does not itself do research logic.",
            styles["qa_a"],
        )
    )

    # 3. TECH STACK
    story.append(Paragraph("3. Technology Stack — Who Does What", styles["h1"]))
    story.append(
        Paragraph(
            "In interviews, do not say only tool names. Explain each tool's responsibility in this project.",
            styles["body"],
        )
    )

    story.append(Paragraph("3.1 Frontend Stack", styles["h2"]))
    story.append(
        section_table(
            [
                ["Technology", "Role in this project", "Why used"],
                ["React.js", "UI for starting research, history list, detail view", "Component-based UI, fast iteration"],
                ["Vite", "Dev server + build bundler", "Fast HMR and simple React setup"],
                ["Axios", "HTTP client for REST calls", "Simple API requests"],
                ["EventSource (SSE)", "Live streaming of research progress", "Server pushes updates without polling delay"],
            ],
            [1.3 * inch, 2.7 * inch, 2.5 * inch],
        )
    )
    story.append(Spacer(1, 0.12 * inch))
    story.append(
        Paragraph(
            "<b>React's job:</b> collect topic/depth, call backend, subscribe to SSE stream, render status pipeline, "
            "sub-questions, agent steps, sources, and final report. React does not run agents.",
            styles["body"],
        )
    )

    story.append(Paragraph("3.2 Backend / API Stack", styles["h2"]))
    story.append(
        section_table(
            [
                ["Technology", "Role in this project", "Why used"],
                ["Python", "Main backend language", "Strong AI/ML ecosystem"],
                ["FastAPI", "REST + SSE API server", "Async, typed, auto OpenAPI docs"],
                ["Uvicorn", "ASGI server running FastAPI", "Production-ready async server"],
                ["Pydantic", "Request/response validation", "Strict schemas, fewer bugs"],
                ["SQLAlchemy", "ORM for research sessions", "Async DB access + models"],
                ["SQLite / PostgreSQL", "Persist sessions, sources, reports", "SQLite for local; Postgres for Docker"],
            ],
            [1.4 * inch, 2.6 * inch, 2.5 * inch],
        )
    )
    story.append(Spacer(1, 0.12 * inch))
    story.append(
        Paragraph(
            "<b>FastAPI vs REST:</b> REST is the API style (resources + HTTP verbs). FastAPI is the framework that implements "
            "that REST API. This project also uses SSE streaming endpoints for live updates.",
            styles["body"],
        )
    )

    story.append(Paragraph("3.3 AI / Agent Stack", styles["h2"]))
    story.append(
        section_table(
            [
                ["Technology", "Role in this project", "Why used"],
                ["LangGraph", "Orchestrates multi-step workflow as a graph", "Controlled stateful pipeline"],
                ["CrewAI", "Defines role-based agents and sequential tasks", "Clear agent roles + crew execution"],
                ["OpenAI LLM", "Reasoning engine for each agent", "Planning, analysis, report writing"],
                ["Tavily", "Web search tool for evidence gathering", "Search API designed for AI agents"],
                ["MCP Server", "Exposes tools to external clients (e.g. Cursor)", "Interoperable tool interface"],
            ],
            [1.3 * inch, 2.7 * inch, 2.5 * inch],
        )
    )

    story.append(Paragraph("3.4 LangGraph vs CrewAI (very important interview point)", styles["h2"]))
    story.append(
        bullets(
            [
                "<b>LangGraph</b> = workflow brain / state machine. It decides order: plan → research → verify → synthesize.",
                "<b>CrewAI</b> = worker agents inside each step. Each agent has role, goal, backstory, and tasks.",
                "LangGraph manages <b>when</b> work happens and what state is carried forward.",
                "CrewAI manages <b>how</b> a specialist agent performs one phase of work.",
                "Together: LangGraph = orchestra conductor; CrewAI agents = musicians.",
            ],
            styles["bullet"],
        )
    )

    story.append(PageBreak())

    # 4. DETAILED WORKING
    story.append(Paragraph("4. End-to-End Working Flow", styles["h1"]))
    story.append(Paragraph("Step-by-step runtime flow", styles["h2"]))
    story.append(
        bullets(
            [
                "<b>1. User submits topic</b> in React form (depth: quick / standard / deep).",
                "<b>2. Frontend</b> calls <font face='Courier'>POST /api/research</font>.",
                "<b>3. FastAPI</b> creates DB row with status <font face='Courier'>pending</font>, then starts background pipeline.",
                "<b>4. Frontend</b> selects the new session and opens SSE: <font face='Courier'>GET /api/research/{id}/stream</font>.",
                "<b>5. Research service</b> sets status to <font face='Courier'>planning</font> and publishes first live update.",
                "<b>6. LangGraph</b> runs nodes one by one using stream mode; after each node, DB is updated and SSE event is pushed.",
                "<b>7. Plan node</b>: CrewAI Planner creates sub-questions JSON.",
                "<b>8. Research node</b>: Tavily searches each question; Researcher agent summarizes findings.",
                "<b>9. Verify node</b>: Fact Checker cross-validates claims and reliability.",
                "<b>10. Synthesize node</b>: Analyst + Report Writer produce final due-diligence report.",
                "<b>11. Status becomes completed</b>; UI shows report, sources, and full agent activity trail.",
            ],
            styles["bullet"],
        )
    )

    story.append(Paragraph("Pipeline statuses", styles["h2"]))
    story.append(
        section_table(
            [
                ["Status", "Meaning"],
                ["pending", "Created in DB, pipeline not started yet"],
                ["planning", "Planner agent decomposing topic into sub-questions"],
                ["researching", "Web search + researcher analysis in progress / just finished plan"],
                ["verifying", "Fact checking / cross-validation phase"],
                ["synthesizing", "Analyst + writer generating final report"],
                ["completed", "Report ready"],
                ["failed", "Error occurred; error_message saved"],
            ],
            [1.5 * inch, 5.0 * inch],
        )
    )

    # 5. COMPONENT DETAILS
    story.append(Paragraph("5. Component-by-Component Responsibilities", styles["h1"]))

    story.append(Paragraph("5.1 React Frontend", styles["h2"]))
    story.append(
        bullets(
            [
                "<b>App.jsx</b> — layout: form + history sidebar + detail panel.",
                "<b>ResearchForm.jsx</b> — start research; list history with status badges.",
                "<b>ResearchDetail.jsx</b> — live pipeline UI, agent steps, sources, report.",
                "<b>client.js</b> — REST helpers + <font face='Courier'>streamResearch()</font> via EventSource.",
            ],
            styles["bullet"],
        )
    )

    story.append(Paragraph("5.2 FastAPI Backend", styles["h2"]))
    story.append(
        bullets(
            [
                "<b>main.py</b> — app bootstrap, CORS, health endpoint, router include.",
                "<b>api/research.py</b> — REST endpoints + SSE stream endpoint.",
                "<b>services/research_service.py</b> — runs LangGraph stream, persists intermediate state, publishes progress events.",
                "<b>services/progress.py</b> — in-memory pub/sub queues for SSE subscribers.",
                "<b>models/</b> — SQLAlchemy ResearchSession + Pydantic response schemas.",
            ],
            styles["bullet"],
        )
    )

    story.append(Paragraph("5.3 LangGraph Workflow", styles["h2"]))
    story.append(
        Paragraph(
            "File: <font face='Courier'>backend/app/graph/workflow.py</font>. Defines <b>GraphState</b> (topic, depth, sub_questions, "
            "sources, report, agent_steps, status, error). Nodes: <b>plan → research → verify → synthesize → END</b>. "
            "Agent steps accumulate using operator.add annotation.",
            styles["body"],
        )
    )

    story.append(Paragraph("5.4 CrewAI Agents", styles["h2"]))
    story.append(
        section_table(
            [
                ["Agent", "Responsibility", "Output"],
                ["Planner", "Break topic into N sub-questions by depth", "JSON list of questions"],
                ["Web Researcher", "Analyze Tavily search results", "Cited research summary"],
                ["Fact Checker", "Cross-validate claims, flag issues", "Verification report"],
                ["Research Analyst", "Strategic synthesis of verified findings", "Insights / risks / opportunities"],
                ["Report Writer", "Executive due-diligence markdown report", "Final report with citations"],
            ],
            [1.4 * inch, 2.7 * inch, 2.4 * inch],
        )
    )

    story.append(Paragraph("5.5 Tavily", styles["h2"]))
    story.append(
        Paragraph(
            "Tavily is the web evidence engine. For each sub-question it returns title, URL, snippet, relevance score. "
            "Results are de-duplicated by URL across queries. This grounds the agents in real web data instead of pure hallucination.",
            styles["body"],
        )
    )

    story.append(Paragraph("5.6 MCP Server", styles["h2"]))
    story.append(
        Paragraph(
            "MCP (Model Context Protocol) style server on port <b>8001</b> exposes tools for external hosts "
            "(for example Cursor): <font face='Courier'>search_web</font>, <font face='Courier'>research_status</font>, "
            "<font face='Courier'>list_research</font>. It is a tool gateway — not the main UI backend.",
            styles["body"],
        )
    )

    story.append(Paragraph("5.7 Database", styles["h2"]))
    story.append(
        bullets(
            [
                "Stores research sessions: topic, status, depth, sub_questions, sources, report, agent_steps, errors, timestamps.",
                "Local default: SQLite (<font face='Courier'>aiosqlite</font>).",
                "Docker compose: PostgreSQL 16 with asyncpg.",
                "Acts as audit trail — important for due diligence trust.",
            ],
            styles["bullet"],
        )
    )

    story.append(PageBreak())

    # 6. API
    story.append(Paragraph("6. API Design", styles["h1"]))
    story.append(
        section_table(
            [
                ["Method", "Endpoint", "Purpose"],
                ["POST", "/api/research", "Create research session + start pipeline"],
                ["GET", "/api/research", "List recent sessions"],
                ["GET", "/api/research/{id}", "Fetch full session details"],
                ["GET", "/api/research/{id}/stream", "SSE live progress stream"],
                ["DELETE", "/api/research/{id}", "Delete session"],
                ["GET", "/health", "Backend health + API key config checks"],
            ],
            [0.9 * inch, 2.5 * inch, 3.1 * inch],
        )
    )
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph("Streaming design (interview talking point)", styles["h2"]))
    story.append(
        Paragraph(
            "Earlier, the UI looked frozen because the pipeline used a single <font face='Courier'>invoke()</font> and wrote "
            "results only at the end. Now the service uses LangGraph <font face='Courier'>stream(stream_mode='values')</font>, "
            "persists after each node, and publishes to SSE subscribers. The React client uses EventSource to update UI immediately "
            "after planning, researching, verifying, and synthesizing.",
            styles["body"],
        )
    )

    # 7. DATA FLOW
    story.append(Paragraph("7. Data Flow Through Graph State", styles["h1"]))
    story.append(
        bullets(
            [
                "<b>Input state:</b> topic, depth, session_id, empty lists/strings.",
                "<b>After plan:</b> sub_questions + planner agent_step; status moves forward.",
                "<b>After research:</b> raw_sources + research_summary + researcher step.",
                "<b>After verify:</b> verified_sources + verification_summary + fact-checker step.",
                "<b>After synthesize:</b> report + analysis + writer/analyst step; status completed.",
                "UI reads these fields from DB snapshots pushed over SSE.",
            ],
            styles["bullet"],
        )
    )

    # 8. PROJECT STRUCTURE
    story.append(Paragraph("8. Project Structure", styles["h1"]))
    structure = """
multi agent system/
├── frontend/                 # React.js + Vite UI
│   └── src/
│       ├── api/client.js     # REST + SSE client
│       ├── components/       # Form, List, Detail
│       └── App.jsx
├── backend/
│   └── app/
│       ├── api/research.py   # FastAPI routes
│       ├── agents/crew.py    # CrewAI agents & crews
│       ├── graph/workflow.py # LangGraph pipeline
│       ├── models/           # DB + Pydantic schemas
│       ├── services/         # research, tavily, progress, mcp
│       └── main.py
├── mcp_server/server.py      # External tool server
├── docker-compose.yml
└── README.md
"""
    story.append(Preformatted(structure.strip("\n"), styles["code"]))

    # 9. INTERVIEW Q&A
    story.append(Paragraph("9. Interview Q&A (Expected Answers)", styles["h1"]))

    qa = [
        (
            "Q1. Explain your project in 60 seconds.",
            "It is a multi-agent due diligence platform. Users submit a topic; FastAPI starts a LangGraph pipeline; "
            "CrewAI agents plan questions, research via Tavily, verify facts, and write a cited report. "
            "React shows live progress through SSE while results are persisted in the database.",
        ),
        (
            "Q2. Why multi-agent instead of one big prompt?",
            "Specialization improves quality and debuggability. Planner focuses on question design, researcher on evidence, "
            "fact checker on verification, writer on communication. Failures are easier to locate stage-by-stage, and outputs "
            "are auditable via agent_steps.",
        ),
        (
            "Q3. Difference between LangGraph and CrewAI here?",
            "LangGraph orchestrates the stateful workflow graph (order + state transitions). CrewAI implements role-based agents "
            "and sequential tasks inside each graph node. LangGraph = control flow; CrewAI = agent execution.",
        ),
        (
            "Q4. Is this REST or FastAPI?",
            "Both. REST is the architectural style of endpoints. FastAPI is the Python framework implementing those endpoints "
            "plus SSE streaming. FastAPI ≠ alternative to REST; it is a way to build REST APIs.",
        ),
        (
            "Q5. How does streaming work?",
            "Research service streams LangGraph node outputs, saves each intermediate state to DB, and publishes events to "
            "in-memory queues. The /stream endpoint sends Server-Sent Events. React EventSource updates UI in real time.",
        ),
        (
            "Q6. Where does real-world data come from?",
            "Tavily Search API. Agents do not invent sources silently; search results with titles/URLs/snippets are stored and cited.",
        ),
        (
            "Q7. What is MCP doing?",
            "MCP server exposes research tools (search_web, status, list) so external AI hosts can use this platform's capabilities "
            "as tools. It is an integration boundary, separate from the main React/FastAPI user flow.",
        ),
        (
            "Q8. How do you handle failures?",
            "Pipeline exceptions set status=failed and store error_message. UI shows friendly messages for API key issues. "
            "Health endpoint reports key misconfiguration early.",
        ),
        (
            "Q9. Scalability considerations?",
            "Currently in-memory SSE pub/sub and thread-pool graph execution suit single-instance demos. For scale: Redis pub/sub, "
            "task queue (Celery/RQ/Arq), horizontal API workers, Postgres, and rate-limited Tavily/OpenAI calls.",
        ),
        (
            "Q10. Security considerations?",
            "API keys in .env (not committed), CORS allowlist, input validation via Pydantic, and no secrets in frontend. "
            "Further hardening: auth, rate limits, and output sanitization for untrusted web content.",
        ),
        (
            "Q11. Why React + FastAPI combination?",
            "React gives interactive research UX; FastAPI gives fast async Python APIs that integrate cleanly with AI libraries. "
            "Clear frontend/backend split helps independent deployment and testing.",
        ),
        (
            "Q12. What did you personally implement around streaming?",
            "Replaced end-only invoke persistence with node-level stream updates, added progress pub/sub, SSE endpoint, "
            "and React EventSource consumption so planning/research/verify/report stages appear live.",
        ),
    ]
    for q, a in qa:
        story.append(Paragraph(q, styles["qa_q"]))
        story.append(Paragraph(a, styles["qa_a"]))

    story.append(PageBreak())

    # 10. TALKING POINTS
    story.append(Paragraph("10. Resume / Interview Talking Points", styles["h1"]))
    story.append(
        bullets(
            [
                "Built a full-stack multi-agent research platform with React.js frontend and FastAPI backend.",
                "Designed a LangGraph orchestration pipeline with CrewAI role-based agents (planner, researcher, fact checker, analyst, writer).",
                "Integrated Tavily for real-time web evidence gathering with source citation tracking.",
                "Implemented SSE streaming so users see planning and intermediate agent outputs live, not only at completion.",
                "Persisted full audit trail (status, sub-questions, sources, agent_steps, report) in SQL database.",
                "Exposed MCP-compatible tools for external agent hosts to search and inspect research sessions.",
                "Used Pydantic schemas + SQLAlchemy models for typed contracts between API and persistence layers.",
            ],
            styles["bullet"],
        )
    )

    story.append(Paragraph("11. Local Ports & Run Summary", styles["h1"]))
    story.append(
        section_table(
            [
                ["Service", "Port", "URL"],
                ["React Frontend", "5173", "http://localhost:5173"],
                ["FastAPI Backend", "8000", "http://localhost:8000"],
                ["API Docs (Swagger)", "8000", "http://localhost:8000/docs"],
                ["MCP Server", "8001", "http://localhost:8001"],
                ["PostgreSQL (Docker)", "5432", "localhost:5432"],
            ],
            [2.2 * inch, 1.2 * inch, 3.1 * inch],
        )
    )

    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("12. One-Line Architecture Memory Hook", styles["h1"]))
    story.append(
        Paragraph(
            "<b>React asks → FastAPI accepts → LangGraph orchestrates → CrewAI agents work → Tavily gathers evidence → "
            "DB stores audit trail → SSE streams live progress → MCP exposes tools externally.</b>",
            styles["body"],
        )
    )

    story.append(Spacer(1, 0.4 * inch))
    story.append(
        Paragraph(
            "End of documentation — use this to explain architecture, stack responsibilities, and design decisions confidently in interviews.",
            styles["cover_sub"],
        )
    )

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
        title="Research & Due Diligence Platform — Interview Documentation",
        author="Multi Agent System Project",
    )
    doc.build(story, onFirstPage=add_header_footer, onLaterPages=add_header_footer)
    print(OUTPUT)


if __name__ == "__main__":
    build()
