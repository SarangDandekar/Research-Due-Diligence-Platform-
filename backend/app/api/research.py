from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.research import ResearchSession
from app.models.schemas import ResearchCreate, ResearchListItem, ResearchResponse, ResearchStatus
from app.services.research_service import run_research_pipeline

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
