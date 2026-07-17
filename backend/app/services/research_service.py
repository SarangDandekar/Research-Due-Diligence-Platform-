import asyncio
import queue as thread_queue
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from sqlalchemy import select

from app.core.database import async_session
from app.graph.workflow import research_graph
from app.models.research import ResearchSession
from app.models.schemas import ResearchStatus
from app.services.progress import publish

_executor = ThreadPoolExecutor(max_workers=4)


def session_snapshot(research: ResearchSession) -> dict:
    return {
        "id": research.id,
        "topic": research.topic,
        "status": research.status,
        "depth": research.depth,
        "sub_questions": research.sub_questions or [],
        "sources": research.sources or [],
        "report": research.report,
        "agent_steps": research.agent_steps or [],
        "error_message": research.error_message,
        "created_at": research.created_at.isoformat() if research.created_at else None,
        "updated_at": research.updated_at.isoformat() if research.updated_at else None,
    }


async def _apply_state(research: ResearchSession, state: dict, *, final: bool = False) -> None:
    if "sub_questions" in state and state["sub_questions"]:
        research.sub_questions = state["sub_questions"]
    if state.get("verified_sources"):
        research.sources = state["verified_sources"]
    elif state.get("raw_sources"):
        research.sources = state["raw_sources"]
    if state.get("report"):
        research.report = state["report"]
    if "agent_steps" in state:
        research.agent_steps = state["agent_steps"]
    if final:
        research.status = ResearchStatus.COMPLETED.value
    elif state.get("status"):
        research.status = state["status"]
    research.updated_at = datetime.utcnow()


async def run_research_pipeline(session_id: int) -> None:
    async with async_session() as db:
        result = await db.execute(select(ResearchSession).where(ResearchSession.id == session_id))
        research = result.scalar_one_or_none()
        if not research:
            return

        try:
            research.status = ResearchStatus.PLANNING.value
            research.updated_at = datetime.utcnow()
            await db.commit()
            await db.refresh(research)
            await publish(session_id, session_snapshot(research))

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

            state_queue: thread_queue.Queue = thread_queue.Queue()

            def _run_stream() -> None:
                try:
                    for state in research_graph.stream(initial_state, stream_mode="values"):
                        state_queue.put(("state", state))
                    state_queue.put(("done", None))
                except Exception as exc:  # noqa: BLE001 - surfaced to pipeline
                    state_queue.put(("error", exc))

            _executor.submit(_run_stream)

            last_state: dict | None = None
            while True:
                kind, payload = await asyncio.to_thread(state_queue.get)
                if kind == "error":
                    raise payload
                if kind == "done":
                    break

                last_state = payload
                result = await db.execute(
                    select(ResearchSession).where(ResearchSession.id == session_id)
                )
                research = result.scalar_one()
                await _apply_state(research, payload, final=False)
                await db.commit()
                await db.refresh(research)
                await publish(session_id, session_snapshot(research))

            if last_state is not None:
                result = await db.execute(
                    select(ResearchSession).where(ResearchSession.id == session_id)
                )
                research = result.scalar_one()
                await _apply_state(research, last_state, final=True)
                await db.commit()
                await db.refresh(research)
                await publish(session_id, session_snapshot(research))

        except Exception as exc:
            result = await db.execute(select(ResearchSession).where(ResearchSession.id == session_id))
            research = result.scalar_one_or_none()
            if research:
                research.status = ResearchStatus.FAILED.value
                research.error_message = str(exc)
                research.updated_at = datetime.utcnow()
                await db.commit()
                await db.refresh(research)
                await publish(session_id, session_snapshot(research))
            raise
