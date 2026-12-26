"""
Question Generator Module
Uses Google Gemini API to generate adaptive, level-wise interview questions.
Includes retry logic for rate limit handling.
"""
import json
import time
from google import genai
from google.genai import types
from typing import List, Dict, Optional
from app.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GEMINI_THINKING_LEVEL,
    GEMINI_MAX_RETRIES,
    GEMINI_RETRY_DELAY,
)

# Initialize Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)


def _call_gemini(prompt: str, fallback: str = "") -> str:
    """
    Call Gemini with retry logic for rate limits (429 errors).
    Returns the response text, or the fallback string on failure.
    """
    config = (
        types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_level=GEMINI_THINKING_LEVEL)
        )
        if GEMINI_THINKING_LEVEL
        else None
    )
    for attempt in range(GEMINI_MAX_RETRIES):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=config,
            )
            return response.text.strip()
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "503" in error_str or "quota" in error_str.lower() or "rate" in error_str.lower() or "unavailable" in error_str.lower():
                wait_time = GEMINI_RETRY_DELAY * (attempt + 1)
                print(f"[Gemini] Retryable error (attempt {attempt+1}/{GEMINI_MAX_RETRIES}). Waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"[Gemini] Error: {e}")
                return fallback
    print(f"[Gemini] All {GEMINI_MAX_RETRIES} retries exhausted.")
    return fallback


def select_relevant_skills(
    job_title: str,
    job_description: str,
    matched_skills: List[str],
    candidate_skills: List[str],
) -> List[str]:
    """
    Ask Gemini to select the most relevant skills to test
    from the intersection of candidate skills and job requirements.
    """
    if not matched_skills:
        return candidate_skills[:5]

    if len(matched_skills) <= 5:
        return matched_skills

    prompt = f"""You are a technical interview planner for the role of {job_title}.
Job Description: {job_description}

The candidate has the following skills that match this role:
{json.dumps(matched_skills)}

Select the 5 MOST IMPORTANT skills to test in an interview for this role.
Order them by importance (most important first).

Return ONLY a JSON array of skill names, nothing else.
Example: ["Python", "Django", "REST API", "PostgreSQL", "Docker"]"""

    text = _call_gemini(prompt, fallback="")
    if text:
        try:
            # Clean markdown code block if present
            if text.startswith("```"):
                text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            skills = json.loads(text)
            if isinstance(skills, list) and len(skills) > 0:
                return skills[:5]
        except Exception as e:
            print(f"Error parsing skills selection: {e}")

    return matched_skills[:5]


def generate_question(
    job_title: str,
    job_description: str,
    skill: str,
    difficulty: str,
    candidate_skills: List[str],
    qa_history: List[Dict] = None,
) -> str:
    """
    Generate a single interview question for a given skill and difficulty level.
    """
    history_text = ""
    if qa_history:
        history_parts = []
        for qa in qa_history[-3:]:  # Last 3 Q&As for context
            history_parts.append(
                f"Q ({qa.get('skill', '')}, {qa.get('difficulty', '')}): "
                f"{qa.get('question', '')}\n"
                f"A: {qa.get('answer', 'No answer')}\n"
                f"Score: {qa.get('score', 'N/A')}/10"
            )
        history_text = "\n\n".join(history_parts)

    difficulty_guidance = {
        "basic": "Test foundational knowledge. Ask about core concepts, definitions, or simple use cases. Suitable for someone just learning this skill.",
        "intermediate": "Test applied knowledge. Ask about practical scenarios, common patterns, best practices, or debugging strategies. The candidate has shown basic understanding.",
        "hard": "Test deep expertise. Ask about advanced topics, edge cases, performance optimization, architecture decisions, or complex real-world problem-solving. The candidate has shown solid intermediate understanding.",
    }

    prompt = f"""You are a senior technical interviewer for the role of {job_title}.
Job Description: {job_description}

The candidate's resume shows experience with: {', '.join(candidate_skills)}
You are currently testing their knowledge of: {skill}
Difficulty level: {difficulty.upper()}

{difficulty_guidance.get(difficulty, '')}

{"Previous questions and answers in this interview:" + chr(10) + history_text if history_text else "This is the first question."}

Generate exactly ONE {difficulty} level technical interview question about {skill} that:
- Tests practical, applied understanding (not just textbook definitions)
- Is specific enough to have a concrete answer
- Relates to real-world scenarios when possible
- Is concise (1-3 sentences max)
- Does NOT repeat any previous questions
- Is appropriate for the {job_title} role

Return ONLY the question text, nothing else. No numbering, no labels, no quotes."""

    fallback = f"Explain your experience with {skill} and how you have applied it in your projects."
    question = _call_gemini(prompt, fallback=fallback)

    # Clean up
    question = question.lstrip("0123456789.)- ")
    if question.startswith('"') and question.endswith('"'):
        question = question[1:-1]
    return question


def generate_followup_prompt(answer: str) -> Optional[str]:
    """
    Check if the answer is too short/vague and generate an elaboration prompt.
    Returns None if the answer is sufficient.
    """
    word_count = len(answer.split())
    if word_count < 15 and answer.lower() not in ["i don't know", "i dont know", "no idea", "pass", "skip"]:
        return "Could you elaborate on that? Please provide more details or examples to help me better understand your knowledge."
    return None
