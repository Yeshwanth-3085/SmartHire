from typing import Optional
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field


class InterviewQuestion(SQLModel, table=True):
    __tablename__ = "interview_questions"

    id: Optional[int] = Field(default=None, primary_key=True)
    interview_id: int = Field(foreign_key="interviews.id")
    skill: str = ""
    difficulty: str = "basic"  # basic, intermediate, hard
    question_text: str = ""
    answer_text: str = ""
    score: float = Field(default=0.0)
    relevance_score: float = Field(default=0.0)
    accuracy_score: float = Field(default=0.0)
    depth_score: float = Field(default=0.0)
    feedback: str = ""
    order_num: int = Field(default=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class InterviewQuestionRead(SQLModel):
    id: int
    interview_id: int
    skill: str
    difficulty: str
    question_text: str
    answer_text: str
    score: float
    relevance_score: float
    accuracy_score: float
    depth_score: float
    feedback: str
    order_num: int
    created_at: datetime
