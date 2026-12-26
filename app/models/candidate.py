from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, JSON, Column


class CandidateBase(SQLModel):
    name: str = ""
    email: str = ""
    phone: str = ""


class Candidate(CandidateBase, table=True):
    __tablename__ = "candidates"

    id: Optional[int] = Field(default=None, primary_key=True)
    resume_path: str = ""
    extracted_skills: List[str] = Field(default=[], sa_column=Column(JSON))
    extracted_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CandidateRead(CandidateBase):
    id: int
    resume_path: str
    extracted_skills: List[str]
    extracted_data: Dict[str, Any]
    created_at: datetime
