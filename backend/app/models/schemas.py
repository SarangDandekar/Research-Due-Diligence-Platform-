from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class ResearchStatus(str, Enum):
    PENDING = "pending"
    PLANNING = "planning"
    RESEARCHING = "researching"
    VERIFYING = "verifying"
    SYNTHESIZING = "synthesizing"
    COMPLETED = "completed"
    FAILED = "failed"


class ResearchCreate(BaseModel):
    topic: str = Field(..., min_length=3, max_length=500)
    depth: str = Field(default="standard", pattern="^(quick|standard|deep)$")


class SubQuestion(BaseModel):
    question: str
    priority: int = 1


class SourceCitation(BaseModel):
    title: str
    url: str
    snippet: str
    relevance_score: float = 0.0


class AgentStep(BaseModel):
    agent_name: str
    action: str
    output: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ResearchResponse(BaseModel):
    id: int
    topic: str
    status: ResearchStatus
    depth: str
    sub_questions: list[SubQuestion] = []
    sources: list[SourceCitation] = []
    report: str | None = None
    agent_steps: list[AgentStep] = []
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ResearchListItem(BaseModel):
    id: int
    topic: str
    status: ResearchStatus
    depth: str
    created_at: datetime

    model_config = {"from_attributes": True}
