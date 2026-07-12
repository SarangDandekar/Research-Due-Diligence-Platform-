"""
MCP Research Server

Exposes research platform tools via HTTP for MCP-compatible clients.
Can be used standalone or integrated with Cursor/other MCP hosts.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.models.research import ResearchSession
from app.services.tavily_service import tavily_service

engine = create_engine(settings.database_url_sync)
SyncSession = sessionmaker(bind=engine)

mcp_app = FastAPI(
    title="Research MCP Server",
    description="MCP-compatible tools for the Research & Due Diligence Platform",
    version="1.0.0",
)


class SearchWebRequest(BaseModel):
    query: str = Field(..., min_length=1)
    max_results: int = Field(default=5, ge=1, le=10)


class SearchWebResponse(BaseModel):
    results: list[dict]
    query: str


class StartResearchRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    depth: str = Field(default="standard")


@mcp_app.get("/health")
def health():
    return {"status": "healthy", "server": "research-mcp"}


@mcp_app.get("/tools")
def list_tools():
    """List available MCP tools."""
    return {
        "tools": [
            {
                "name": "search_web",
                "description": "Search the web for information using Tavily",
                "endpoint": "/tools/search_web",
                "method": "POST",
            },
            {
                "name": "research_status",
                "description": "Get status of a research session",
                "endpoint": "/tools/research_status/{session_id}",
                "method": "GET",
            },
            {
                "name": "list_research",
                "description": "List recent research sessions",
                "endpoint": "/tools/list_research",
                "method": "GET",
            },
        ]
    }


@mcp_app.post("/tools/search_web", response_model=SearchWebResponse)
def search_web(payload: SearchWebRequest):
    try:
        results = tavily_service.search(payload.query, max_results=payload.max_results)
        return SearchWebResponse(results=results, query=payload.query)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@mcp_app.get("/tools/research_status/{session_id}")
def research_status(session_id: int):
    with SyncSession() as db:
        research = db.execute(
            select(ResearchSession).where(ResearchSession.id == session_id)
        ).scalar_one_or_none()
        if not research:
            raise HTTPException(status_code=404, detail="Session not found")
        return {
            "id": research.id,
            "topic": research.topic,
            "status": research.status,
            "depth": research.depth,
            "sub_questions": research.sub_questions,
            "sources_count": len(research.sources or []),
            "has_report": bool(research.report),
            "created_at": research.created_at.isoformat() if research.created_at else None,
        }


@mcp_app.get("/tools/list_research")
def list_research(limit: int = 20):
    with SyncSession() as db:
        rows = db.execute(
            select(ResearchSession).order_by(ResearchSession.created_at.desc()).limit(limit)
        ).scalars().all()
        return [
            {
                "id": r.id,
                "topic": r.topic,
                "status": r.status,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("MCP_PORT", "8001"))
    uvicorn.run("server:mcp_app", host="0.0.0.0", port=port, reload=True)
