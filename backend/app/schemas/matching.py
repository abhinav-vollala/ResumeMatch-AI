"""Pydantic schemas for Phase 4 Hybrid Resume-Job Matching Engine."""

from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from app.schemas.profile import JobProfileResponse, ResumeProfileResponse, SkillItem


class MatchLevel(str, Enum):
    """Categorical match level tiers."""

    EXCELLENT = "Excellent Match"
    STRONG = "Strong Match"
    MODERATE = "Moderate Match"
    FAIR = "Fair Match"
    LOW = "Low Match"


class RecommendationType(str, Enum):
    """Classification of recommendations."""

    CRITICAL = "critical"
    IMPROVEMENT = "improvement"
    STRENGTH = "strength"


class PartialSkillMatch(BaseModel):
    """Skill match that is related or partially satisfied."""

    candidate_skill: str = Field(..., description="Skill present on candidate resume")
    required_skill: str = Field(..., description="Job requirement skill partially satisfied")
    relationship: str = Field(..., description="Explanation of relationship e.g. 'Framework of Python'")
    candidate_evidence: Optional[str] = Field(None, description="Concrete snippet from resume demonstrating the related skill")


class AlternativeGroupMatchResult(BaseModel):
    """Result of evaluating an alternative choice skill group."""

    group_name: str = Field(..., description="Alternative group description e.g. 'Tableau or Power BI'")
    satisfied: bool = Field(..., description="Whether at least one skill in this alternative group is satisfied")
    is_required: bool = Field(True, description="Whether this group was required or preferred")
    matched_skills: List[str] = Field(default_factory=list, description="Skills present in candidate profile satisfying this group")
    missing_skills: List[str] = Field(default_factory=list, description="Skills not found in candidate profile")
    matched_evidence: Dict[str, str] = Field(default_factory=dict, description="Evidence snippets for matched skills in this group")


class SkillMatchResult(BaseModel):
    """Detailed breakdown of technical and soft skill overlap."""

    score: float = Field(..., description="Overall skill match score 0-100")
    matched_required_skills: List[SkillItem] = Field(default_factory=list)
    missing_required_skills: List[SkillItem] = Field(default_factory=list)
    matched_preferred_skills: List[SkillItem] = Field(default_factory=list)
    missing_preferred_skills: List[SkillItem] = Field(default_factory=list)
    matched_soft_skills: List[str] = Field(default_factory=list)
    partial_matches: List[PartialSkillMatch] = Field(default_factory=list)
    alternative_group_matches: List[AlternativeGroupMatchResult] = Field(default_factory=list)
    required_coverage_pct: float = Field(..., description="Percentage of required skills satisfied")
    preferred_coverage_pct: float = Field(..., description="Percentage of preferred skills satisfied")


class ExperienceMatchResult(BaseModel):
    """Evaluation of candidate work experience against job requirements."""

    score: float = Field(..., description="Experience match score 0-100")
    candidate_years: Optional[float] = Field(None, description="Candidate estimated experience in years")
    required_min_years: Optional[float] = Field(None, description="Job minimum experience requirement")
    required_max_years: Optional[float] = Field(None, description="Job maximum experience requirement")
    seniority_level: Optional[str] = Field(None, description="Inferred seniority tier")
    meets_requirement: bool = Field(..., description="Whether candidate meets minimum experience criteria")
    explanation: str = Field(..., description="Human-readable explanation of experience evaluation")


class EducationMatchResult(BaseModel):
    """Evaluation of candidate education against job requirements."""

    score: float = Field(..., description="Education match score 0-100")
    candidate_degree: Optional[str] = Field(None, description="Highest degree held by candidate")
    required_degree: Optional[str] = Field(None, description="Degree required by job")
    candidate_field: Optional[str] = Field(None, description="Major / Field of study")
    required_fields: List[str] = Field(default_factory=list, description="Acceptable fields of study")
    meets_requirement: bool = Field(..., description="Whether candidate satisfies educational requirements")
    explanation: str = Field(..., description="Human-readable explanation of education evaluation")


class KeywordMatchResult(BaseModel):
    """Analysis of domain and technical keyword coverage."""

    score: float = Field(..., description="Keyword coverage score 0-100")
    matched_keywords: List[str] = Field(default_factory=list)
    missing_keywords: List[str] = Field(default_factory=list)
    coverage_pct: float = Field(..., description="Percentage of domain keywords present")


class ScoreBreakdown(BaseModel):
    """Component scores and weights making up the overall compatibility index."""

    skills_score: float = Field(..., description="Normalized structured skill score (Weight: 35%)")
    semantic_score: float = Field(..., description="Normalized dense semantic embedding score (Weight: 25%)")
    tfidf_score: float = Field(..., description="Normalized TF-IDF lexical cosine score (Weight: 20%)")
    experience_score: float = Field(..., description="Normalized experience evaluation score (Weight: 10%)")
    education_score: float = Field(..., description="Normalized education alignment score (Weight: 5%)")
    keyword_score: float = Field(..., description="Normalized keyword coverage score (Weight: 5%)")

    # Weighted contribution points
    skills_weighted: float = Field(..., description="Weighted points contributed by skills")
    semantic_weighted: float = Field(..., description="Weighted points contributed by semantic similarity")
    tfidf_weighted: float = Field(..., description="Weighted points contributed by TF-IDF")
    experience_weighted: float = Field(..., description="Weighted points contributed by experience")
    education_weighted: float = Field(..., description="Weighted points contributed by education")
    keyword_weighted: float = Field(..., description="Weighted points contributed by keywords")


class RecommendationItem(BaseModel):
    """Actionable recommendation for resume improvement."""

    type: RecommendationType = Field(..., description="Category of recommendation")
    title: str = Field(..., description="Concise recommendation header")
    description: str = Field(..., description="Detailed, evidence-based guidance")


class MatchResultResponse(BaseModel):
    """Complete hybrid match result response."""

    overall_score: float = Field(..., description="Engineered compatibility score from 0 to 100")
    match_level: MatchLevel = Field(..., description="Qualitative match tier")
    score_breakdown: ScoreBreakdown = Field(...)
    skill_analysis: SkillMatchResult = Field(...)
    experience_analysis: ExperienceMatchResult = Field(...)
    education_analysis: EducationMatchResult = Field(...)
    keyword_analysis: KeywordMatchResult = Field(...)
    why_this_score: List[str] = Field(default_factory=list, description="Narrative bullet points explaining score")
    recommendations: List[RecommendationItem] = Field(default_factory=list, description="Prioritized recommendations")
    resume_profile: ResumeProfileResponse = Field(..., description="Extracted candidate profile")
    job_profile: JobProfileResponse = Field(..., description="Extracted job profile")
