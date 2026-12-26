"""
WebSocket Interview Handler
Manages the real-time interview flow: question generation, answer scoring,
level progression, and final score calculation.
"""
import json
import asyncio
from datetime import datetime, timezone
from fastapi import WebSocket, WebSocketDisconnect
from sqlmodel import Session, select
from app.database import engine
from app.models.interview import Interview
from app.models.candidate import Candidate
from app.models.job_role import JobRole
from app.models.question import InterviewQuestion
from app.services.question_generator import (
    select_relevant_skills,
    generate_question,
    generate_followup_prompt,
)
from app.services.answer_scorer import score_answer
from app.config import (
    BASIC_TO_INTERMEDIATE_THRESHOLD,
    INTERMEDIATE_TO_HARD_THRESHOLD,
    QUESTION_TIMEOUT_SECONDS,
    WARNING_BEFORE_TIMEOUT_SECONDS,
)


async def send_json(ws: WebSocket, data: dict):
    """Send JSON data through WebSocket."""
    await ws.send_text(json.dumps(data))


async def receive_json(ws: WebSocket) -> dict:
    """Receive and parse JSON data from WebSocket."""
    text = await ws.receive_text()
    return json.loads(text)


async def handle_interview(websocket: WebSocket, interview_id: int):
    """
    Main interview WebSocket handler.
    Flow: Connect → Load data → For each skill: generate questions at progressive
    difficulty → Score answers → Calculate final scores → Send report.
    """
    await websocket.accept()

    # Load interview data
    with Session(engine) as session:
        interview = session.get(Interview, interview_id)
        if not interview:
            await send_json(websocket, {
                "type": "error",
                "message": "Interview not found"
            })
            await websocket.close()
            return

        candidate = session.get(Candidate, interview.candidate_id)
        job_role = session.get(JobRole, interview.job_role_id)

        if not candidate or not job_role:
            await send_json(websocket, {
                "type": "error",
                "message": "Candidate or job role not found"
            })
            await websocket.close()
            return

        # Store data we need
        interview_data = {
            "id": interview.id,
            "matched_skills": list(interview.matched_skills),
            "candidate_skills": list(candidate.extracted_skills),
            "candidate_name": candidate.name,
            "job_title": job_role.title,
            "job_description": job_role.description,
        }

        # Update interview status
        interview.status = "in_progress"
        interview.started_at = datetime.now(timezone.utc)
        session.add(interview)
        session.commit()

    try:
        # Select relevant skills to test
        skills_to_test = select_relevant_skills(
            interview_data["job_title"],
            interview_data["job_description"],
            interview_data["matched_skills"],
            interview_data["candidate_skills"],
        )

        # Send initial connection info
        await send_json(websocket, {
            "type": "connected",
            "candidate_name": interview_data["candidate_name"],
            "job_title": interview_data["job_title"],
            "skills_to_test": skills_to_test,
            "total_skills": len(skills_to_test),
            "message": f"Welcome! We'll be testing your knowledge across {len(skills_to_test)} skill areas."
        })

        # Wait for the candidate to click "Start Interview"
        while True:
            msg = await receive_json(websocket)
            if msg.get("type") == "ready":
                break
            elif msg.get("type") == "ping":
                await send_json(websocket, {"type": "pong"})

        # Track all Q&A for context
        qa_history = []
        question_order = 0
        total_score = 0.0
        max_score = 0.0
        skill_scores = {}

        # Interview loop: for each skill, progressive difficulty
        for skill_idx, skill in enumerate(skills_to_test):
            skill_total = 0.0
            skill_max = 0.0
            skill_level_reached = "basic"
            skill_questions = []

            # Notify skill change
            await send_json(websocket, {
                "type": "skill_change",
                "skill": skill,
                "skill_number": skill_idx + 1,
                "total_skills": len(skills_to_test),
                "message": f"Now testing: {skill} ({skill_idx + 1}/{len(skills_to_test)})"
            })

            # Progressive difficulty levels
            levels = ["basic", "intermediate", "hard"]
            thresholds = {
                "basic": BASIC_TO_INTERMEDIATE_THRESHOLD,
                "intermediate": INTERMEDIATE_TO_HARD_THRESHOLD,
            }

            for level in levels:
                question_order += 1

                # Generate question
                question_text = generate_question(
                    job_title=interview_data["job_title"],
                    job_description=interview_data["job_description"],
                    skill=skill,
                    difficulty=level,
                    candidate_skills=interview_data["candidate_skills"],
                    qa_history=qa_history,
                )

                # Send question
                await send_json(websocket, {
                    "type": "question",
                    "question_text": question_text,
                    "skill": skill,
                    "difficulty": level,
                    "question_number": question_order,
                    "skill_number": skill_idx + 1,
                    "total_skills": len(skills_to_test),
                })

                # Wait for answer with timeout
                answer_text = ""
                try:
                    # Wait for answer
                    answer_received = False
                    while not answer_received:
                        try:
                            response = await asyncio.wait_for(
                                receive_json(websocket),
                                timeout=QUESTION_TIMEOUT_SECONDS
                            )

                            if response.get("type") == "answer":
                                answer_text = response.get("text", "").strip()

                                # Check if answer needs elaboration
                                followup = generate_followup_prompt(answer_text)
                                if followup and response.get("is_final", True):
                                    await send_json(websocket, {
                                        "type": "elaborate",
                                        "message": followup,
                                    })
                                    # Wait for elaborated answer
                                    try:
                                        elab_response = await asyncio.wait_for(
                                            receive_json(websocket),
                                            timeout=60
                                        )
                                        if elab_response.get("type") == "answer":
                                            answer_text = (
                                                answer_text + " " +
                                                elab_response.get("text", "")
                                            ).strip()
                                    except asyncio.TimeoutError:
                                        pass  # Use original short answer

                                answer_received = True

                            elif response.get("type") == "ping":
                                await send_json(websocket, {"type": "pong"})

                        except asyncio.TimeoutError:
                            await send_json(websocket, {
                                "type": "timeout",
                                "message": "Time's up for this question. Moving on."
                            })
                            answer_text = ""
                            answer_received = True

                except Exception as e:
                    print(f"Error receiving answer: {e}")
                    answer_text = ""

                # Score the answer
                scores = score_answer(
                    job_title=interview_data["job_title"],
                    skill=skill,
                    difficulty=level,
                    question=question_text,
                    answer=answer_text,
                )

                overall_score = scores.get("overall", 0)
                skill_total += overall_score
                skill_max += 10.0
                skill_level_reached = level

                # Save question to database
                with Session(engine) as session:
                    q = InterviewQuestion(
                        interview_id=interview_id,
                        skill=skill,
                        difficulty=level,
                        question_text=question_text,
                        answer_text=answer_text,
                        score=overall_score,
                        relevance_score=scores.get("relevance", 0),
                        accuracy_score=scores.get("accuracy", 0),
                        depth_score=scores.get("depth", 0),
                        feedback=scores.get("feedback", ""),
                        order_num=question_order,
                    )
                    session.add(q)
                    session.commit()

                # Add to history for context
                qa_history.append({
                    "skill": skill,
                    "difficulty": level,
                    "question": question_text,
                    "answer": answer_text,
                    "score": overall_score,
                })

                # Send score to candidate
                await send_json(websocket, {
                    "type": "scored",
                    "score": overall_score,
                    "relevance": scores.get("relevance", 0),
                    "accuracy": scores.get("accuracy", 0),
                    "depth": scores.get("depth", 0),
                    "feedback": scores.get("feedback", ""),
                    "difficulty": level,
                    "skill": skill,
                })

                # Check if candidate can progress to next level
                threshold = thresholds.get(level)
                if threshold and overall_score < threshold:
                    # Not enough score to progress — move to next skill
                    await send_json(websocket, {
                        "type": "level_result",
                        "message": f"Moving to the next skill area.",
                        "skill": skill,
                        "level_reached": level,
                    })
                    break

                # Small pause between questions
                await asyncio.sleep(0.5)

            # Record skill results
            total_score += skill_total
            max_score += skill_max
            skill_scores[skill] = {
                "score": round(skill_total, 1),
                "max": round(skill_max, 1),
                "percentage": round((skill_total / skill_max * 100) if skill_max > 0 else 0, 1),
                "level_reached": skill_level_reached,
                "questions": len([q for q in qa_history if q["skill"] == skill]),
            }

        # Calculate final results
        score_percentage = round((total_score / max_score * 100) if max_score > 0 else 0, 1)

        # Update interview in database
        with Session(engine) as session:
            interview = session.get(Interview, interview_id)
            interview.status = "completed"
            interview.total_score = round(total_score, 1)
            interview.max_score = round(max_score, 1)
            interview.score_percentage = score_percentage
            interview.skill_scores = skill_scores
            interview.num_questions = question_order
            interview.completed_at = datetime.now(timezone.utc)
            session.add(interview)
            session.commit()

        # Send completion message
        await send_json(websocket, {
            "type": "complete",
            "total_score": round(total_score, 1),
            "max_score": round(max_score, 1),
            "score_percentage": score_percentage,
            "skill_scores": skill_scores,
            "total_questions": question_order,
            "message": "Interview complete! Thank you for your responses.",
        })

    except WebSocketDisconnect:
        print(f"WebSocket disconnected for interview {interview_id}")
        # Mark interview as cancelled if disconnected mid-way
        with Session(engine) as session:
            interview = session.get(Interview, interview_id)
            if interview and interview.status == "in_progress":
                interview.status = "cancelled"
                interview.completed_at = datetime.now(timezone.utc)
                session.add(interview)
                session.commit()

    except Exception as e:
        print(f"Interview error: {e}")
        try:
            await send_json(websocket, {
                "type": "error",
                "message": f"An error occurred: {str(e)}"
            })
        except Exception:
            pass

        # Mark interview with error status
        with Session(engine) as session:
            interview = session.get(Interview, interview_id)
            if interview:
                interview.status = "cancelled"
                interview.completed_at = datetime.now(timezone.utc)
                session.add(interview)
                session.commit()
