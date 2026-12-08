"""Keyword coverage analyzer matching domain terminology between resume and job."""

import re
from typing import List, Set
from app.schemas.matching import KeywordMatchResult
from app.schemas.profile import JobProfileResponse, ResumeProfileResponse


class KeywordMatcher:
    """Measures how well candidate resume reflects key domain terminology."""

    def match_keywords(
        self,
        resume: ResumeProfileResponse,
        job: JobProfileResponse,
    ) -> KeywordMatchResult:
        """
        Calculates domain keyword coverage.
        """
        job_keywords = job.keywords
        if not job_keywords:
            # Fallback: extract tools & technologies list as keyword set
            job_keywords = job.tools_and_technologies

        if not job_keywords:
            return KeywordMatchResult(
                score=100.0,
                matched_keywords=[],
                missing_keywords=[],
                coverage_pct=100.0,
            )

        # Build full resume text representation for fast matching
        resume_corpus = self._build_resume_corpus(resume)

        matched: List[str] = []
        missing: List[str] = []

        for kw in job_keywords:
            kw_clean = kw.strip().lower()
            if not kw_clean:
                continue

            pattern = re.compile(rf"\b{re.escape(kw_clean)}\b", re.IGNORECASE)
            if pattern.search(resume_corpus):
                matched.append(kw)
            else:
                missing.append(kw)

        total_kw = len(matched) + len(missing)
        coverage_pct = round((len(matched) / max(1, total_kw)) * 100.0, 1)

        # Base score is coverage percentage
        score = coverage_pct

        return KeywordMatchResult(
            score=max(0.0, min(100.0, score)),
            matched_keywords=matched,
            missing_keywords=missing,
            coverage_pct=coverage_pct,
        )

    def _build_resume_corpus(self, resume: ResumeProfileResponse) -> str:
        """Assembles all text chunks from resume."""
        chunks = []
        if resume.summary:
            chunks.append(resume.summary)
        for s in resume.skills:
            chunks.append(s.canonical_name)
            chunks.append(s.name)
        for exp in resume.experience:
            if exp.role:
                chunks.append(exp.role)
            if exp.company:
                chunks.append(exp.company)
            chunks.extend(exp.responsibilities)
            chunks.extend(exp.technologies)
        for proj in resume.projects:
            chunks.append(proj.name)
            if proj.description:
                chunks.append(proj.description)
            chunks.extend(proj.bullet_points)
            chunks.extend(proj.technologies)
        for sec_text in resume.raw_sections.values():
            chunks.append(sec_text)

        return " ".join(chunks).lower()


_keyword_matcher = None


def get_keyword_matcher() -> KeywordMatcher:
    """Singleton getter for KeywordMatcher."""
    global _keyword_matcher
    if _keyword_matcher is None:
        _keyword_matcher = KeywordMatcher()
    return _keyword_matcher
