import asyncio
from datetime import datetime

from sqlalchemy import select

from app.core.database import async_session
from app.graph.workflow import research_graph
from app.models.research import ResearchSession
from app.models.schemas import ResearchStatus


async def run_research_pipeline(session_id: int) -> None:
    async with async_session() as db:
        result = await db.execute(select(ResearchSession).where(ResearchSession.id == session_id))
        research = result.scalar_one_or_none()
        if not research:
            return

        try:
            research.status = ResearchStatus.PLANNING.value
            await db.commit()

            initial_state = {
                "topic": research.topic,
                "depth": research.depth,
                "session_id": session_id,
                "sub_questions": [],
                "raw_sources": [],
                "verified_sources": [],
                "research_summary": "",
                "verification_summary": "",
                "analysis": "",
                "report": "",
                "agent_steps": [],
                "status": "planning",
                "error": None,
            }

            final_state = await asyncio.to_thread(research_graph.invoke, initial_state)

            result = await db.execute(select(ResearchSession).where(ResearchSession.id == session_id))
            research = result.scalar_one()
            research.sub_questions = final_state.get("sub_questions", [])
            research.sources = final_state.get("verified_sources", final_state.get("raw_sources", []))
            research.report = final_state.get("report", "")
            research.agent_steps = final_state.get("agent_steps", [])
            research.status = ResearchStatus.COMPLETED.value
            research.updated_at = datetime.utcnow()
            await db.commit()

        except Exception as exc:
            result = await db.execute(select(ResearchSession).where(ResearchSession.id == session_id))
            research = result.scalar_one_or_none()
            if research:
                research.status = ResearchStatus.FAILED.value
                research.error_message = str(exc)
                research.updated_at = datetime.utcnow()
                await db.commit()
            raise
