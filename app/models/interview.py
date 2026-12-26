from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, JSON, Column


class Interview(SQLModel, table=True):
    __tablename__ = "interviews"

    id: Optional[int] = Field(default=None, primary_key=True)
    candidate_id: int = Field(foreign_key="candidates.id")
    job_role_id: int = Field(foreign_key="job_roles.id")
    status: str = Field(default="pending")  # pending, in_progress, completed, cancelled
    matched_skills: List[str] = Field(default=[], sa_column=Column(JSON))
    total_score: float = Field(default=0.0)
    max_score: float = Field(default=0.0)
    score_percentage: float = Field(default=0.0)
    skill_scores: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    num_questions: int = Field(default=0)
    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class InterviewRead(SQLModel):
    id: int
    candidate_id: int
    job_role_id: int
    status: str
    matched_skills: List[str]
    total_score: float
    max_score: float
    score_percentage: float
    skill_scores: Dict[str, Any]
    num_questions: int
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime


class InterviewStart(SQLModel):
    candidate_id: int
    job_role_id: int
