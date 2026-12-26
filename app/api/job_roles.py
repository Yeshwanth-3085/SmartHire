"""
Job Roles API - CRUD endpoints for managing job roles.
"""
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.database import get_session
from app.models.job_role import JobRole, JobRoleCreate, JobRoleUpdate, JobRoleRead

router = APIRouter(prefix="/api/job-roles", tags=["Job Roles"])


@router.get("", response_model=List[JobRoleRead])
def list_job_roles(session: Session = Depends(get_session)):
    """List all job roles."""
    roles = session.exec(select(JobRole).order_by(JobRole.created_at.desc())).all()
    return roles


@router.post("", response_model=JobRoleRead, status_code=201)
def create_job_role(data: JobRoleCreate, session: Session = Depends(get_session)):
    """Create a new job role."""
    role = JobRole(**data.model_dump())
    session.add(role)
    session.commit()
    session.refresh(role)
    return role


@router.get("/{role_id}", response_model=JobRoleRead)
def get_job_role(role_id: int, session: Session = Depends(get_session)):
    """Get a specific job role."""
    role = session.get(JobRole, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Job role not found")
    return role


@router.put("/{role_id}", response_model=JobRoleRead)
def update_job_role(
    role_id: int,
    data: JobRoleUpdate,
    session: Session = Depends(get_session),
):
    """Update a job role."""
    role = session.get(JobRole, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Job role not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(role, key, value)
    role.updated_at = datetime.now(timezone.utc)

    session.add(role)
    session.commit()
    session.refresh(role)
    return role


@router.delete("/{role_id}")
def delete_job_role(role_id: int, session: Session = Depends(get_session)):
    """Delete a job role."""
    role = session.get(JobRole, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Job role not found")
    from app.models.interview import Interview
    from app.models.question import InterviewQuestion
    interviews = session.exec(select(Interview).where(Interview.job_role_id == role_id)).all()
    for iv in interviews:
        questions = session.exec(select(InterviewQuestion).where(InterviewQuestion.interview_id == iv.id)).all()
        for q in questions:
            session.delete(q)
        session.delete(iv)

    session.delete(role)
    session.commit()
    return {"ok": True, "message": "Job role deleted"}
