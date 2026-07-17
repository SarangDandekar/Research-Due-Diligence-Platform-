import asyncio
import json

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.research import ResearchSession
from app.models.schemas import ResearchCreate, ResearchListItem, ResearchResponse, ResearchStatus
from app.services.progress import subscribe, unsubscribe
from app.services.research_service import session_snapshot, run_research_pipeline

router = APIRouter(prefix="/api/research", tags=["research"])


@router.post("", response_model=ResearchResponse, status_code=201)
async def create_research(
    payload: ResearchCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    research = ResearchSession(
        topic=payload.topic,
        depth=payload.depth,
        status=ResearchStatus.PENDING.value,
    )
    db.add(research)
    await db.commit()
    await db.refresh(research)

    background_tasks.add_task(run_research_pipeline, research.id)

    return research


@router.get("", response_model=list[ResearchListItem])
async def list_research(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ResearchSession).order_by(ResearchSession.created_at.desc()).limit(50)
    )
    return result.scalars().all()


@router.get("/{research_id}/stream")
async def stream_research(research_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ResearchSession).where(ResearchSession.id == research_id))
    research = result.scalar_one_or_none()
    if not research:
        raise HTTPException(status_code=404, detail="Research session not found")

    initial = session_snapshot(research)
    already_done = research.status in (
        ResearchStatus.COMPLETED.value,
        ResearchStatus.FAILED.value,
    )

    async def event_generator():
        queue = await subscribe(research_id)
        try:
            # Send current snapshot immediately so UI is not blank
            yield f"data: {json.dumps(initial)}\n\n"

            if already_done:
                return

            while True:
                try:
                    payload = await asyncio.wait_for(queue.get(), timeout=25)
                except asyncio.TimeoutError:
                    yield ": keepalive\n\n"
                    continue

                yield f"data: {json.dumps(payload)}\n\n"
                if payload.get("status") in (
                    ResearchStatus.COMPLETED.value,
                    ResearchStatus.FAILED.value,
                ):
                    break
        finally:
            await unsubscribe(research_id, queue)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/{research_id}", response_model=ResearchResponse)
async def get_research(research_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ResearchSession).where(ResearchSession.id == research_id))
    research = result.scalar_one_or_none()
    if not research:
        raise HTTPException(status_code=404, detail="Research session not found")
    return research


@router.delete("/{research_id}", status_code=204)
async def delete_research(research_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ResearchSession).where(ResearchSession.id == research_id))
    research = result.scalar_one_or_none()
    if not research:
        raise HTTPException(status_code=404, detail="Research session not found")
    await db.delete(research)
    await db.commit()
