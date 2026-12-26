"""
Candidates API - Upload resumes, list and view candidates.
"""
import os
import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlmodel import Session, select
from app.database import get_session
from app.config import MEDIA_DIR
from app.models.candidate import Candidate, CandidateRead
from app.services.resume_parser import extract_text
from app.services.skill_extractor import extract_all

router = APIRouter(prefix="/api/candidates", tags=["Candidates"])


@router.get("", response_model=List[CandidateRead])
def list_candidates(session: Session = Depends(get_session)):
    """List all candidates."""
    candidates = session.exec(
        select(Candidate).order_by(Candidate.created_at.desc())
    ).all()
    return candidates


@router.post("", response_model=CandidateRead, status_code=201)
async def create_candidate(
    resume: UploadFile = File(...),
    session: Session = Depends(get_session),
):
    """Upload a resume and create a candidate with extracted data."""
    # Validate file type
    allowed_extensions = {".pdf", ".docx", ".doc"}
    file_ext = os.path.splitext(resume.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file_ext}. Upload PDF or DOCX."
        )

    # Save file
    file_id = str(uuid.uuid4())[:8]
    filename = f"{file_id}_{resume.filename}"
    file_path = MEDIA_DIR / filename

    content = await resume.read()
    with open(file_path, "wb") as f:
        f.write(content)

    # Extract text and parse resume
    try:
        text = extract_text(str(file_path))
        if not text.strip():
            raise ValueError("Could not extract text from resume")
        extracted = extract_all(text)
    except Exception as e:
        # Clean up file on failure
        if file_path.exists():
            os.remove(file_path)
        raise HTTPException(
            status_code=422,
            detail=f"Failed to parse resume: {str(e)}"
        )

    # Create candidate
    candidate = Candidate(
        name=extracted.get("name", ""),
        email=extracted.get("email", ""),
        phone=extracted.get("phone", ""),
        resume_path=str(filename),
        extracted_skills=extracted.get("skills", []),
        extracted_data=extracted,
    )
    session.add(candidate)
    session.commit()
    session.refresh(candidate)
    return candidate


@router.get("/{candidate_id}", response_model=CandidateRead)
def get_candidate(candidate_id: int, session: Session = Depends(get_session)):
    """Get a specific candidate."""
    candidate = session.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate


@router.delete("/{candidate_id}")
def delete_candidate(candidate_id: int, session: Session = Depends(get_session)):
    """Delete a candidate and their resume file."""
    candidate = session.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    # Delete resume file
    if candidate.resume_path:
        file_path = MEDIA_DIR / candidate.resume_path
        if file_path.exists():
            os.remove(file_path)

    from app.models.interview import Interview
    from app.models.question import InterviewQuestion
    interviews = session.exec(select(Interview).where(Interview.candidate_id == candidate_id)).all()
    for iv in interviews:
        questions = session.exec(select(InterviewQuestion).where(InterviewQuestion.interview_id == iv.id)).all()
        for q in questions:
            session.delete(q)
        session.delete(iv)

    session.delete(candidate)
    session.commit()
    return {"ok": True, "message": "Candidate deleted"}
