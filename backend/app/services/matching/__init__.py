"""Matching service package for ResumeMatch AI."""

from app.schemas.matching import (
    EducationMatchResult,
    ExperienceMatchResult,
    KeywordMatchResult,
    MatchLevel,
    MatchResultResponse,
    PartialSkillMatch,
    RecommendationItem,
    RecommendationType,
    ScoreBreakdown,
    SkillMatchResult,
)
from app.services.matching.education_matcher import (
    EducationMatcher,
    get_education_matcher,
)
from app.services.matching.experience_matcher import (
    ExperienceMatcher,
    get_experience_matcher,
)
from app.services.matching.explanations import (
    ExplanationEngine,
    get_explanation_engine,
)
from app.services.matching.keyword_matcher import (
    KeywordMatcher,
    get_keyword_matcher,
)
from app.services.matching.matcher import (
    HybridMatchingEngine,
    get_matching_engine,
    match_resume_to_job,
)
from app.services.matching.semantic_matcher import (
    SemanticMatcher,
    get_semantic_matcher,
)
from app.services.matching.skill_matcher import (
    SkillMatcher,
    get_skill_matcher,
)
from app.services.matching.tfidf_matcher import (
    TfidfMatcher,
    get_tfidf_matcher,
)

__all__ = [
    "HybridMatchingEngine",
    "get_matching_engine",
    "match_resume_to_job",
    "SkillMatcher",
    "get_skill_matcher",
    "TfidfMatcher",
    "get_tfidf_matcher",
    "SemanticMatcher",
    "get_semantic_matcher",
    "ExperienceMatcher",
    "get_experience_matcher",
    "EducationMatcher",
    "get_education_matcher",
    "KeywordMatcher",
    "get_keyword_matcher",
    "ExplanationEngine",
    "get_explanation_engine",
    "MatchResultResponse",
    "ScoreBreakdown",
    "SkillMatchResult",
    "ExperienceMatchResult",
    "EducationMatchResult",
    "KeywordMatchResult",
    "RecommendationItem",
    "RecommendationType",
    "MatchLevel",
    "PartialSkillMatch",
]
