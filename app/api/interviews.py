"""
Interviews API - Start interviews, get details and reports.
"""
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.database import get_session
from app.models.interview import Interview, InterviewRead, InterviewStart
from app.models.candidate import Candidate
from app.models.job_role import JobRole
from app.models.question import InterviewQuestion, InterviewQuestionRead
from app.services.skill_extractor import match_skills_with_job

router = APIRouter(prefix="/api/interviews", tags=["Interviews"])


@router.get("", response_model=List[InterviewRead])
def list_interviews(
    status: Optional[str] = None,
    session: Session = Depends(get_session),
):
    """List all interviews, optionally filtered by status."""
    query = select(Interview).order_by(Interview.created_at.desc())
    if status:
        query = query.where(Interview.status == status)
    interviews = session.exec(query).all()
    return interviews


@router.post("/start", response_model=InterviewRead, status_code=201)
def start_interview(data: InterviewStart, session: Session = Depends(get_session)):
    """Create and start a new interview for a candidate and job role."""
    # Validate candidate
    candidate = session.get(Candidate, data.candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    # Validate job role
    job_role = session.get(JobRole, data.job_role_id)
    if not job_role:
        raise HTTPException(status_code=404, detail="Job role not found")

    if not job_role.is_active:
        raise HTTPException(status_code=400, detail="Job role is not active")

    # Match candidate skills with job requirements
    matched = match_skills_with_job(
        candidate.extracted_skills,
        job_role.required_skills,
    )

    # If no skills match, use candidate's top skills as fallback
    if not matched:
        matched = candidate.extracted_skills[:5]

    # Create interview
    interview = Interview(
        candidate_id=data.candidate_id,
        job_role_id=data.job_role_id,
        status="pending",
        matched_skills=matched,
    )
    session.add(interview)
    session.commit()
    session.refresh(interview)
    return interview


@router.get("/{interview_id}", response_model=InterviewRead)
def get_interview(interview_id: int, session: Session = Depends(get_session)):
    """Get interview details."""
    interview = session.get(Interview, interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    return interview


@router.get("/{interview_id}/report")
def get_interview_report(interview_id: int, session: Session = Depends(get_session)):
    """Get a full interview report with all questions and scores."""
    interview = session.get(Interview, interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    candidate = session.get(Candidate, interview.candidate_id)
    job_role = session.get(JobRole, interview.job_role_id)

    questions = session.exec(
        select(InterviewQuestion)
        .where(InterviewQuestion.interview_id == interview_id)
        .order_by(InterviewQuestion.order_num)
    ).all()

    return {
        "interview": interview,
        "candidate": {
            "id": candidate.id,
            "name": candidate.name,
            "email": candidate.email,
            "skills": candidate.extracted_skills,
        },
        "job_role": {
            "id": job_role.id,
            "title": job_role.title,
            "required_skills": job_role.required_skills,
        },
        "questions": [
            {
                "id": q.id,
                "skill": q.skill,
                "difficulty": q.difficulty,
                "question_text": q.question_text,
                "answer_text": q.answer_text,
                "score": q.score,
                "relevance_score": q.relevance_score,
                "accuracy_score": q.accuracy_score,
                "depth_score": q.depth_score,
                "feedback": q.feedback,
                "order_num": q.order_num,
            }
            for q in questions
        ],
        "summary": {
            "total_score": interview.total_score,
            "max_score": interview.max_score,
            "score_percentage": interview.score_percentage,
            "skill_scores": interview.skill_scores,
            "questions_answered": len(questions),
            "matched_skills": interview.matched_skills,
        },
    }

@router.delete("/{interview_id}", status_code=204)
def delete_interview(interview_id: int, session: Session = Depends(get_session)):
    """Delete an interview and its associated questions."""
    interview = session.get(Interview, interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    # Delete associated questions manually since cascade isn't strictly defined
    questions = session.exec(select(InterviewQuestion).where(InterviewQuestion.interview_id == interview_id)).all()
    for q in questions:
        session.delete(q)

    # Delete interview
    session.delete(interview)
    session.commit()
    return None
