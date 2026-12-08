"""Weighted score aggregator and match tier classification."""

import math
from app.schemas.matching import MatchLevel, ScoreBreakdown

# Formal component weights (Sum = 1.00)
WEIGHT_SKILLS = 0.35
WEIGHT_SEMANTIC = 0.25
WEIGHT_TFIDF = 0.20
WEIGHT_EXPERIENCE = 0.10
WEIGHT_EDUCATION = 0.05
WEIGHT_KEYWORDS = 0.05


def calculate_score_breakdown(
    skills_score: float,
    semantic_score: float,
    tfidf_score: float,
    experience_score: float,
    education_score: float,
    keyword_score: float,
) -> ScoreBreakdown:
    """
    Combines component scores with strict normalization and safety clamping.
    """
    # Sanitize inputs (ensure finite numbers in [0, 100])
    s_skill = _sanitize_score(skills_score)
    s_sem = _sanitize_score(semantic_score)
    s_tfidf = _sanitize_score(tfidf_score)
    s_exp = _sanitize_score(experience_score)
    s_edu = _sanitize_score(education_score)
    s_kw = _sanitize_score(keyword_score)

    # Calculate weighted contributions
    w_skill = round(s_skill * WEIGHT_SKILLS, 2)
    w_sem = round(s_sem * WEIGHT_SEMANTIC, 2)
    w_tfidf = round(s_tfidf * WEIGHT_TFIDF, 2)
    w_exp = round(s_exp * WEIGHT_EXPERIENCE, 2)
    w_edu = round(s_edu * WEIGHT_EDUCATION, 2)
    w_kw = round(s_kw * WEIGHT_KEYWORDS, 2)

    return ScoreBreakdown(
        skills_score=round(s_skill, 1),
        semantic_score=round(s_sem, 1),
        tfidf_score=round(s_tfidf, 1),
        experience_score=round(s_exp, 1),
        education_score=round(s_edu, 1),
        keyword_score=round(s_kw, 1),
        skills_weighted=w_skill,
        semantic_weighted=w_sem,
        tfidf_weighted=w_tfidf,
        experience_weighted=w_exp,
        education_weighted=w_edu,
        keyword_weighted=w_kw,
    )


def compute_overall_score(breakdown: ScoreBreakdown) -> float:
    """
    Calculates final composite score (0-100) from breakdown.
    """
    total = (
        breakdown.skills_weighted
        + breakdown.semantic_weighted
        + breakdown.tfidf_weighted
        + breakdown.experience_weighted
        + breakdown.education_weighted
        + breakdown.keyword_weighted
    )

    # Clamp strictly to [0.0, 100.0]
    return max(0.0, min(100.0, round(total, 1)))


def determine_match_level(score: float) -> MatchLevel:
    """
    Maps 0-100 score to qualitative match tier.
    """
    if score >= 85.0:
        return MatchLevel.EXCELLENT
    elif score >= 70.0:
        return MatchLevel.STRONG
    elif score >= 50.0:
        return MatchLevel.MODERATE
    elif score >= 35.0:
        return MatchLevel.FAIR
    else:
        return MatchLevel.LOW


def _sanitize_score(val: float) -> float:
    """Guards against NaN, Infinity, negative values, and values > 100."""
    if val is None or math.isnan(val) or math.isinf(val):
        return 0.0
    return max(0.0, min(100.0, float(val)))
