"""Normalization helpers for dates, degree titles, contact info, and bullet points."""

import re
from datetime import datetime
from typing import List, Optional, Tuple

MONTH_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}

DEGREE_STANDARDIZATION = [
    (re.compile(r"\b(?:ph\.?d|doctor\s+of\s+philosophy|doctorate)\b", re.IGNORECASE), "Doctorate / Ph.D."),
    (re.compile(r"\b(?:m\.?s\.?c?|m\.?tech|master(?:'s)?(?:\s+of\s+science|\s+of\s+engineering|\s+degree)?|mba|mca)\b", re.IGNORECASE), "Master's Degree"),
    (re.compile(r"\b(?:b\.?s\.?c?|b\.?tech|b\.?e\.?|bachelor(?:'s)?(?:\s+of\s+science|\s+of\s+engineering|\s+of\s+technology|\s+degree)?|bca|bba)\b", re.IGNORECASE), "Bachelor's Degree"),
    (re.compile(r"\b(?:associate(?:'s)?(?:\s+degree)?|a\.?s\.?|a\.?a\.?)\b", re.IGNORECASE), "Associate Degree"),
    (re.compile(r"\b(?:high\s+school|secondary\s+school|diploma)\b", re.IGNORECASE), "High School / Diploma"),
]


BULLET_CHARS = r"•◦▪▫■►✔✓\-\*\+–—>"


def clean_bullets(text: str) -> List[str]:
    """Split text into cleaned, unwrapped bullet points."""
    if not text:
        return []

    lines = [l.strip() for l in text.split("\n") if l.strip()]
    bullets: List[str] = []
    current_bullet: List[str] = []

    for line in lines:
        is_bullet_start = bool(re.match(rf"^[{BULLET_CHARS}]|^\d+[\.\)]\s*|^[a-zA-Z][\.\)]\s*", line))
        cleaned = re.sub(rf"^[\s{BULLET_CHARS}]+|^\d+[\.\)]\s*|^[a-zA-Z][\.\)]\s*", "", line).strip()
        if not cleaned:
            continue

        if is_bullet_start or not current_bullet:
            if current_bullet:
                bullet_str = " ".join(current_bullet).strip()
                if len(bullet_str) > 5:
                    bullets.append(bullet_str)
            current_bullet = [cleaned]
        else:
            current_bullet.append(cleaned)

    if current_bullet:
        bullet_str = " ".join(current_bullet).strip()
        if len(bullet_str) > 5:
            bullets.append(bullet_str)

    return bullets


def extract_date_range(text: str) -> Tuple[Optional[str], Optional[str], bool, Optional[float]]:
    """
    Extracts start date, end date, is_current flag, and estimated duration in years from text.
    Examples:
      - 'Jan 2020 - Present'
      - '05/2018 – 11/2021'
      - '2019 - 2023'
    """
    if not text:
        return None, None, False, None

    date_range_pattern = re.compile(
        r"((?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?(?:\d{4}|\d{1,2}/\d{4}|\d{1,2}/\d{2}))"
        r"\s*(?:–|-|—|to|until)\s*"
        r"((?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?(?:\d{4}|\d{1,2}/\d{4}|\d{1,2}/\d{2})|present|current|now|ongoing)",
        re.IGNORECASE,
    )

    match = date_range_pattern.search(text)
    if not match:
        # Fallback: check for single year or single date
        single_year_match = re.search(r"\b(20\d{2}|19\d{2})\b", text)
        if single_year_match:
            year = single_year_match.group(1)
            return year, year, False, 1.0
        return None, None, False, None

    start_str = match.group(1).strip()
    end_str = match.group(2).strip()

    is_current = bool(re.search(r"(?:present|current|now|ongoing)", end_str, re.IGNORECASE))
    if is_current:
        end_str = "Present"

    # Estimate duration in years
    duration_years = _calculate_years(start_str, end_str, is_current)

    return start_str, end_str, is_current, duration_years


def _parse_month_year(date_str: str) -> Optional[Tuple[int, int]]:
    """Parse string into (year, month)."""
    date_str = date_str.lower().strip()

    # Pattern: "Jan 2020" or "January 2020"
    m = re.search(r"([a-z]+)\.?\s+(\d{4})", date_str)
    if m:
        month_name = m.group(1)
        year = int(m.group(2))
        month = MONTH_MAP.get(month_name[:3], 1)
        return year, month

    # Pattern: "05/2020"
    m = re.search(r"(\d{1,2})/(\d{4})", date_str)
    if m:
        return int(m.group(2)), int(m.group(1))

    # Pattern: "2020"
    m = re.search(r"\b(20\d{2}|19\d{2})\b", date_str)
    if m:
        return int(m.group(1)), 1

    return None


def _calculate_years(start_str: str, end_str: str, is_current: bool) -> Optional[float]:
    """Calculate approximate duration in years between two date strings."""
    start_parsed = _parse_month_year(start_str)
    if not start_parsed:
        return None

    start_year, start_month = start_parsed

    if is_current:
        now = datetime.now()
        end_year, end_month = now.year, now.month
    else:
        end_parsed = _parse_month_year(end_str)
        if not end_parsed:
            return None
        end_year, end_month = end_parsed

    total_months = (end_year - start_year) * 12 + (end_month - start_month)
    if total_months < 0:
        return None

    # Return rounded to 1 decimal place (minimum 0.1)
    return max(0.1, round(total_months / 12.0, 1))


def standardize_degree(text: str) -> str:
    """Standardizes degree name into standard qualification tier."""
    for pattern, std_name in DEGREE_STANDARDIZATION:
        if pattern.search(text):
            return std_name
    return text.strip()


def extract_links(text: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """Extracts LinkedIn, GitHub, and portfolio URLs from text."""
    linkedin = None
    github = None
    portfolio = None

    # LinkedIn
    li_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_\-\.%]+/?", text, re.IGNORECASE)
    if li_match:
        linkedin = li_match.group(0)
        if not linkedin.startswith("http"):
            linkedin = f"https://{linkedin}"

    # GitHub
    gh_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9_\-\.%]+/?", text, re.IGNORECASE)
    if gh_match:
        github = gh_match.group(0)
        if not github.startswith("http"):
            github = f"https://{github}"

    # Portfolio / personal site
    portfolio_match = re.search(
        r"(?:https?://)?(?:www\.)?([a-zA-Z0-9_\-]+\.(?:io|dev|me|tech|app|vercel\.app|netlify\.app))/?",
        text,
        re.IGNORECASE,
    )
    if portfolio_match and "github.com" not in portfolio_match.group(0) and "linkedin.com" not in portfolio_match.group(0):
        portfolio = portfolio_match.group(0)
        if not portfolio.startswith("http"):
            portfolio = f"https://{portfolio}"

    return linkedin, github, portfolio


def extract_candidate_name(text: str, email: Optional[str] = None) -> Optional[str]:
    """
    Extracts candidate name with multi-signal heuristics:
    1. First non-empty line of contact section (if <= 4 words, no email/URL/digits/colons).
    2. Fallback: parse name from email address (e.g. 'john.doe@gmail.com' -> 'John Doe').
    """
    if not text:
        return None

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    for line in lines[:5]:
        # Filter out lines that look like emails, URLs, titles, or headers
        if re.search(r"[@:/\\|]|resume|curriculum\s+vitae|cv|contact|page\s+\d", line, re.IGNORECASE):
            continue
        if re.search(r"\d{3,}", line):  # Skip phone numbers
            continue

        words = line.split()
        if 1 <= len(words) <= 4 and all(w.isalpha() or w in [".", "-", "'"] for w in words):
            # Format nicely
            return " ".join([w.capitalize() for w in words])

    # Fallback to email username if available
    if email:
        username = email.split("@")[0]
        parts = re.split(r"[._\-]", username)
        clean_parts = [p.capitalize() for p in parts if p.isalpha() and len(p) > 1]
        if 1 <= len(clean_parts) <= 3:
            return " ".join(clean_parts)

    return None
