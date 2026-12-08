"""Master orchestrator for Phase 4 Hybrid Resume-Job Matching Engine."""

from app.schemas.matching import (
    MatchResultResponse,
    ScoreBreakdown,
)
from app.schemas.profile import JobProfileResponse, ResumeProfileResponse
from app.services.matching.education_matcher import get_education_matcher
from app.services.matching.experience_matcher import get_experience_matcher
from app.services.matching.explanations import get_explanation_engine
from app.services.matching.keyword_matcher import get_keyword_matcher
from app.services.matching.scoring import (
    calculate_score_breakdown,
    compute_overall_score,
    determine_match_level,
)
from app.services.matching.semantic_matcher import get_semantic_matcher
from app.services.matching.skill_matcher import get_skill_matcher
from app.services.matching.tfidf_matcher import get_tfidf_matcher


class HybridMatchingEngine:
    """Combines structured skill matching, dense semantic similarity, classical TF-IDF, experience, and education."""

    def __init__(self):
        self.skill_matcher = get_skill_matcher()
        self.tfidf_matcher = get_tfidf_matcher()
        self.semantic_matcher = get_semantic_matcher()
        self.experience_matcher = get_experience_matcher()
        self.education_matcher = get_education_matcher()
        self.keyword_matcher = get_keyword_matcher()
        self.explanation_engine = get_explanation_engine()

    def match(
        self,
        resume: ResumeProfileResponse,
        job: JobProfileResponse,
        raw_resume_text: str = "",
        raw_job_text: str = "",
    ) -> MatchResultResponse:
        """
        Executes complete hybrid matching pipeline across all 6 signals.
        """
        # 1. Structured Skill Matching (35%)
        skill_res = self.skill_matcher.match_skills(resume, job)

        # 2. Dense Semantic Similarity (25%)
        raw_sem, sem_score = self.semantic_matcher.calculate_similarity(resume, job)

        # 3. TF-IDF Lexical Similarity (20%)
        res_full = self._build_full_resume_corpus(resume, raw_resume_text)
        job_full = self._build_full_job_corpus(job, raw_job_text)
        raw_tfidf, tfidf_score = self.tfidf_matcher.calculate_similarity(res_full, job_full)

        # 4. Experience Matching (10%)
        exp_res = self.experience_matcher.match_experience(resume, job)

        # 5. Education Matching (5%)
        edu_res = self.education_matcher.match_education(resume, job)

        # 6. Keyword Coverage (5%)
        kw_res = self.keyword_matcher.match_keywords(resume, job)

        # A job with no recognised skills or keywords cannot be "fully covered".
        # Those parts fall back to semantic similarity instead of scoring 100.
        if not (job.required_skills or job.preferred_skills or job.alternative_skill_groups):
            skill_res = skill_res.model_copy(update={"score": sem_score, "required_coverage_pct": 0.0, "preferred_coverage_pct": 0.0})
        if not (kw_res.matched_keywords or kw_res.missing_keywords):
            kw_res = kw_res.model_copy(update={"score": sem_score, "coverage_pct": 0.0})

        # 7. Weighted Score Aggregation
        breakdown = calculate_score_breakdown(
            skills_score=skill_res.score,
            semantic_score=sem_score,
            tfidf_score=tfidf_score,
            experience_score=exp_res.score,
            education_score=edu_res.score,
            keyword_score=kw_res.score,
        )

        overall_score = compute_overall_score(breakdown)
        match_level = determine_match_level(overall_score)

        # 8. Explainability & Recommendations
        why_this_score = self.explanation_engine.generate_why_this_score(
            overall_score=overall_score,
            match_level=match_level,
            breakdown=breakdown,
            skills=skill_res,
            experience=exp_res,
            education=edu_res,
            keywords=kw_res,
            job=job,
        )

        recommendations = self.explanation_engine.generate_recommendations(
            skills=skill_res,
            experience=exp_res,
            education=edu_res,
            keywords=kw_res,
            resume=resume,
            job=job,
        )

        return MatchResultResponse(
            overall_score=overall_score,
            match_level=match_level,
            score_breakdown=breakdown,
            skill_analysis=skill_res,
            experience_analysis=exp_res,
            education_analysis=edu_res,
            keyword_analysis=kw_res,
            why_this_score=why_this_score,
            recommendations=recommendations,
            resume_profile=resume,
            job_profile=job,
        )

    def _build_full_resume_corpus(self, resume: ResumeProfileResponse, raw_text: str = "") -> str:
        """Assembles comprehensive lexical text from resume."""
        chunks = []
        if raw_text:
            chunks.append(raw_text)
        if resume.summary:
            chunks.append(resume.summary)
        if resume.skills:
            chunks.append(" ".join([s.canonical_name for s in resume.skills]))
        for exp in resume.experience:
            chunks.append(f"{exp.role or ''} {exp.company or ''} {' '.join(exp.responsibilities)} {' '.join(exp.technologies)}")
        for proj in resume.projects:
            chunks.append(f"{proj.name} {proj.description or ''} {' '.join(proj.bullet_points)} {' '.join(proj.technologies)}")
        for sec in resume.raw_sections.values():
            chunks.append(sec)
        return " ".join(chunks)

    def _build_full_job_corpus(self, job: JobProfileResponse, raw_text: str = "") -> str:
        """Assembles comprehensive lexical text from job description."""
        chunks = []
        if raw_text:
            chunks.append(raw_text)
        if job.title:
            chunks.append(job.title)
        if job.summary:
            chunks.append(job.summary)
        if job.required_skills:
            chunks.append(" ".join([s.canonical_name for s in job.required_skills]))
        if job.preferred_skills:
            chunks.append(" ".join([s.canonical_name for s in job.preferred_skills]))
        if job.responsibilities:
            chunks.append(" ".join(job.responsibilities))
        if job.required_qualifications:
            chunks.append(" ".join(job.required_qualifications))
        if job.keywords:
            chunks.append(" ".join(job.keywords))
        for sec in job.raw_sections.values():
            chunks.append(sec)
        return " ".join(chunks)


_matching_engine = None


def get_matching_engine() -> HybridMatchingEngine:
    """Singleton getter for HybridMatchingEngine."""
    global _matching_engine
    if _matching_engine is None:
        _matching_engine = HybridMatchingEngine()
    return _matching_engine


def match_resume_to_job(
    resume: ResumeProfileResponse,
    job: JobProfileResponse,
    raw_resume_text: str = "",
    raw_job_text: str = "",
) -> MatchResultResponse:
    """Convenience helper function to execute matching."""
    engine = get_matching_engine()
    return engine.match(resume, job, raw_resume_text, raw_job_text)
