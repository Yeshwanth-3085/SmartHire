from typing import Optional, List
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, JSON, Column


class JobRoleBase(SQLModel):
    title: str = Field(index=True)
    description: str = ""
    required_skills: List[str] = Field(default=[], sa_column=Column(JSON))
    experience_level: str = Field(default="any")  # junior, mid, senior, any
    is_active: bool = Field(default=True)


class JobRole(JobRoleBase, table=True):
    __tablename__ = "job_roles"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class JobRoleCreate(JobRoleBase):
    pass


class JobRoleUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    required_skills: Optional[List[str]] = None
    experience_level: Optional[str] = None
    is_active: Optional[bool] = None


class JobRoleRead(JobRoleBase):
    id: int
    created_at: datetime
    updated_at: datetime
