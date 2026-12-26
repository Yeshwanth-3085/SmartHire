"""
Dashboard API - Aggregated statistics for the recruiter dashboard.
"""
from fastapi import APIRouter, Depends
from sqlmodel import Session, select, func
from app.database import get_session
from app.models.job_role import JobRole
from app.models.candidate import Candidate
from app.models.interview import Interview

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats")
def get_dashboard_stats(session: Session = Depends(get_session)):
    """Get aggregated dashboard statistics."""
    # Total counts
    total_roles = session.exec(
        select(func.count()).select_from(JobRole)
    ).one()
    active_roles = session.exec(
        select(func.count()).select_from(JobRole).where(JobRole.is_active == True)
    ).one()
    total_candidates = session.exec(
        select(func.count()).select_from(Candidate)
    ).one()
    total_interviews = session.exec(
        select(func.count()).select_from(Interview)
    ).one()
    completed_interviews = session.exec(
        select(func.count()).select_from(Interview).where(Interview.status == "completed")
    ).one()
    in_progress = session.exec(
        select(func.count()).select_from(Interview).where(Interview.status == "in_progress")
    ).one()

    # Average score for completed interviews
    avg_score_result = session.exec(
        select(func.avg(Interview.score_percentage))
        .where(Interview.status == "completed")
    ).one()
    avg_score = round(avg_score_result, 1) if avg_score_result else 0

    # Recent interviews (last 10)
    recent_interviews = session.exec(
        select(Interview).order_by(Interview.created_at.desc()).limit(10)
    ).all()

    recent_list = []
    for interview in recent_interviews:
        candidate = session.get(Candidate, interview.candidate_id)
        job_role = session.get(JobRole, interview.job_role_id)
        recent_list.append({
            "id": interview.id,
            "candidate_name": candidate.name if candidate else "Unknown",
            "job_role_title": job_role.title if job_role else "Unknown",
            "status": interview.status,
            "score_percentage": interview.score_percentage,
            "created_at": interview.created_at.isoformat() if interview.created_at else None,
        })

    return {
        "total_roles": total_roles,
        "active_roles": active_roles,
        "total_candidates": total_candidates,
        "total_interviews": total_interviews,
        "completed_interviews": completed_interviews,
        "in_progress_interviews": in_progress,
        "average_score": avg_score,
        "recent_interviews": recent_list,
    }
