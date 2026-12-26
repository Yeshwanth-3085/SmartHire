"""
Answer Scorer Module
Uses Google Gemini API to evaluate candidate responses
on relevance, accuracy, and depth.
Includes retry logic for rate limit handling.
"""
import json
import time
from google import genai
from google.genai import types
from typing import Dict
from app.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GEMINI_THINKING_LEVEL,
    GEMINI_MAX_RETRIES,
    GEMINI_RETRY_DELAY,
)

# Initialize Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)


def _call_gemini(prompt: str) -> str | None:
    """
    Call Gemini with retry logic for rate limits (429 errors).
    Returns the response text, or None on failure.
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
                print(f"[Gemini Scorer] Retryable error (attempt {attempt+1}/{GEMINI_MAX_RETRIES}). Waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"[Gemini Scorer] Error: {e}")
                return None
    print(f"[Gemini Scorer] All {GEMINI_MAX_RETRIES} retries exhausted.")
    return None


def score_answer(
    job_title: str,
    skill: str,
    difficulty: str,
    question: str,
    answer: str,
) -> Dict:
    """
    Score a candidate's answer using Gemini.
    Returns dict with relevance, accuracy, depth, overall scores and feedback.
    """
    # Handle empty or "I don't know" answers
    if not answer or not answer.strip():
        return {
            "relevance": 0,
            "accuracy": 0,
            "depth": 0,
            "overall": 0,
            "feedback": "No answer was provided."
        }

    skip_phrases = ["i don't know", "i dont know", "no idea", "pass", "skip", "not sure", "no answer"]
    if answer.strip().lower() in skip_phrases:
        return {
            "relevance": 0,
            "accuracy": 0,
            "depth": 0,
            "overall": 0,
            "feedback": "The candidate chose not to answer this question."
        }

    prompt = f"""You are evaluating a candidate's answer in a technical interview for the role of {job_title}.

Skill being tested: {skill}
Difficulty level: {difficulty}
Question: {question}
Candidate's Answer: {answer}

Score the answer on these three criteria, each from 0 to 10:

1. **Relevance** (0-10): Does the answer directly address the question asked? A score of 0 means completely off-topic, 10 means perfectly on-topic.

2. **Accuracy** (0-10): Is the technical content factually correct? A score of 0 means entirely wrong, 10 means completely accurate with no errors.

3. **Depth** (0-10): How thorough and detailed is the explanation? A score of 0 means no substance, 10 means exceptional detail with examples, edge cases, and nuances.

Scoring guidelines:
- Vague or generic answers without technical specifics: max 4 for depth
- Partially correct answers should receive partial credit (4-6)
- Good answers with minor gaps: 7-8
- Excellent, comprehensive answers: 9-10
- Consider the {difficulty} level — a basic question doesn't need as much depth as a hard question

Return ONLY valid JSON in exactly this format, no markdown, no code blocks:
{{"relevance": X, "accuracy": X, "depth": X, "overall": X, "feedback": "2-3 sentence constructive feedback explaining the score"}}

The "overall" score should be the weighted average: (relevance * 0.25 + accuracy * 0.45 + depth * 0.30), rounded to 1 decimal."""

    text = _call_gemini(prompt)

    if text is None:
        # All retries failed — return a default score
        return {
            "relevance": 5,
            "accuracy": 5,
            "depth": 5,
            "overall": 5.0,
            "feedback": "Scoring is temporarily unavailable due to API rate limits. A default score has been assigned. Your answer has been recorded and can be re-scored later."
        }

    try:
        # Clean markdown code blocks if present
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        result = json.loads(text)

        # Validate and clamp scores
        for key in ["relevance", "accuracy", "depth", "overall"]:
            if key in result:
                result[key] = max(0, min(10, float(result[key])))
            else:
                result[key] = 0

        if "feedback" not in result:
            result["feedback"] = "Score evaluated."

        # Recalculate overall for consistency
        result["overall"] = round(
            result["relevance"] * 0.25 +
            result["accuracy"] * 0.45 +
            result["depth"] * 0.30,
            1
        )

        return result

    except Exception as e:
        print(f"Error parsing score JSON: {e}")
        return {
            "relevance": 5,
            "accuracy": 5,
            "depth": 5,
            "overall": 5.0,
            "feedback": f"Could not parse scoring response. A default score has been assigned."
        }
