"""
Skill Extractor Module
Extracts skills, contact info, and experience from resume text.
Uses spaCy PhraseMatcher + RapidFuzz for robust skill detection.
"""
import re
from typing import Dict, Any, List
from rapidfuzz import fuzz, process
from app.config import SPACY_MODEL
from app.services.skills_db import get_all_skills, SKILL_ALIASES

# Try to load spaCy model configured in .env - if unavailable, use regex-only fallback
SPACY_AVAILABLE = False
nlp = None
if SPACY_MODEL:
    try:
        import spacy
        from spacy.matcher import PhraseMatcher
        nlp = spacy.load(SPACY_MODEL)
        SPACY_AVAILABLE = True
    except (OSError, ImportError):
        SPACY_AVAILABLE = False
        nlp = None


# Email regex
EMAIL_PATTERN = re.compile(
    r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
)

# Phone regex (supports various formats)
PHONE_PATTERN = re.compile(
    r'(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{2,4}\)?[\s\-]?)?\d{3,5}[\s\-]?\d{3,5}'
)

# Experience years regex
EXPERIENCE_PATTERN = re.compile(
    r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of)?\s*(?:experience|exp)?',
    re.IGNORECASE
)


def extract_contact_info(text: str) -> Dict[str, str]:
    """Extract name, email, and phone from resume text."""
    info = {"name": "", "email": "", "phone": ""}

    # Extract email
    email_match = EMAIL_PATTERN.search(text)
    if email_match:
        info["email"] = email_match.group()

    # Extract phone
    phone_match = PHONE_PATTERN.search(text)
    if phone_match:
        phone = phone_match.group().strip()
        # Validate: phone should have at least 7 digits
        digits = re.sub(r'\D', '', phone)
        if len(digits) >= 7:
            info["phone"] = phone

    # Extract name - first non-empty line that isn't an email or phone
    lines = text.strip().split('\n')
    for line in lines[:5]:  # Check first 5 lines
        line = line.strip()
        if line and not EMAIL_PATTERN.search(line) and not PHONE_PATTERN.search(line):
            # Skip lines that look like headers/titles
            if len(line) < 50 and not any(
                kw in line.lower() for kw in
                ['resume', 'curriculum', 'objective', 'summary', 'profile', 'address']
            ):
                # Strip common label prefixes (e.g. "Name: John Doe")
                name = re.sub(
                    r'^(?:full\s*)?name\s*[:\-–]\s*', '', line, flags=re.IGNORECASE
                ).strip()
                if name:
                    info["name"] = name
                break

    return info


def extract_skills_with_spacy(text: str) -> List[str]:
    """Extract skills using spaCy PhraseMatcher."""
    if not SPACY_AVAILABLE:
        return extract_skills_regex(text)

    all_skills = get_all_skills()
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")

    # Add skill patterns to matcher
    patterns = [nlp.make_doc(skill) for skill in all_skills]
    matcher.add("SKILLS", patterns)

    doc = nlp(text)
    matches = matcher(doc)

    found_skills = set()
    for match_id, start, end in matches:
        span = doc[start:end]
        # Find the canonical skill name
        matched_text = span.text
        for skill in all_skills:
            if skill.lower() == matched_text.lower():
                found_skills.add(skill)
                break

    return list(found_skills)


def extract_skills_regex(text: str) -> List[str]:
    """Fallback: extract skills using regex pattern matching."""
    all_skills = get_all_skills()
    found_skills = set()
    text_lower = text.lower()

    for skill in all_skills:
        # Use word boundary matching for short skills to avoid false positives
        if len(skill) <= 2:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text, re.IGNORECASE):
                found_skills.add(skill)
        elif skill.lower() in text_lower:
            found_skills.add(skill)

    return list(found_skills)


def extract_skills_fuzzy(text: str, existing_skills: List[str]) -> List[str]:
    """Use fuzzy matching to catch skill name variants."""
    all_skills = get_all_skills()
    additional_skills = set()

    # Tokenize text into potential skill phrases (1-3 word combinations)
    words = text.split()
    phrases = []
    for i in range(len(words)):
        phrases.append(words[i])
        if i + 1 < len(words):
            phrases.append(f"{words[i]} {words[i+1]}")
        if i + 2 < len(words):
            phrases.append(f"{words[i]} {words[i+1]} {words[i+2]}")

    for phrase in phrases:
        phrase_clean = phrase.strip().lower()

        # Check aliases first
        if phrase_clean in SKILL_ALIASES:
            canonical = SKILL_ALIASES[phrase_clean]
            if canonical not in existing_skills:
                additional_skills.add(canonical)
            continue

        # Fuzzy match against all skills
        result = process.extractOne(
            phrase_clean,
            [s.lower() for s in all_skills],
            scorer=fuzz.ratio,
            score_cutoff=85  # High threshold to avoid false positives
        )
        if result:
            matched_lower, score, idx = result
            # Find canonical name
            for skill in all_skills:
                if skill.lower() == matched_lower and skill not in existing_skills:
                    additional_skills.add(skill)
                    break

    return list(additional_skills)


def extract_experience_years(text: str) -> str:
    """Extract years of experience from text."""
    matches = EXPERIENCE_PATTERN.findall(text)
    if matches:
        years = [int(y) for y in matches]
        return f"{max(years)}+ years"
    return "Not specified"


def match_skills_with_job(
    candidate_skills: List[str],
    required_skills: List[str]
) -> List[str]:
    """
    Match candidate skills with job requirements.
    Uses exact match first, then fuzzy match for variants.
    """
    matched = []

    for req_skill in required_skills:
        # Exact match (case-insensitive)
        for cand_skill in candidate_skills:
            if cand_skill.lower() == req_skill.lower():
                matched.append(req_skill)
                break
        else:
            # Fuzzy match
            result = process.extractOne(
                req_skill.lower(),
                [s.lower() for s in candidate_skills],
                scorer=fuzz.ratio,
                score_cutoff=80
            )
            if result:
                matched.append(req_skill)

    return matched


def extract_all(text: str) -> Dict[str, Any]:
    """
    Run the full extraction pipeline on resume text.
    Returns structured data with contact info, skills, and experience.
    """
    # 1. Contact info
    contact = extract_contact_info(text)

    # 2. Skills extraction (spaCy + regex)
    skills = extract_skills_with_spacy(text)

    # 3. Fuzzy matching for additional skills
    fuzzy_skills = extract_skills_fuzzy(text, skills)
    all_skills = list(set(skills + fuzzy_skills))

    # 4. Experience
    experience = extract_experience_years(text)

    return {
        "name": contact["name"],
        "email": contact["email"],
        "phone": contact["phone"],
        "skills": sorted(all_skills),
        "experience": experience,
        "raw_text_length": len(text),
    }
