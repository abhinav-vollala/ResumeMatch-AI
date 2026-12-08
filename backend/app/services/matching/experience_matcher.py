"""Experience matching engine evaluating candidate tenure against job criteria."""

from typing import Optional
from app.schemas.matching import ExperienceMatchResult
from app.schemas.profile import JobProfileResponse, ResumeProfileResponse


class ExperienceMatcher:
    """Evaluates candidate work experience against job description requirements."""

    def match_experience(
        self,
        resume: ResumeProfileResponse,
        job: JobProfileResponse,
    ) -> ExperienceMatchResult:
        """
        Calculates experience compatibility score and explanation.
        """
        cand_years = resume.total_years_experience
        req = job.experience_requirements

        if req is None or (req.min_years is None and req.level is None):
            # No experience requirement declared in job description
            return ExperienceMatchResult(
                score=100.0,
                candidate_years=cand_years,
                required_min_years=None,
                required_max_years=None,
                seniority_level=None,
                meets_requirement=True,
                explanation="No explicit minimum years of experience required by the position.",
            )

        min_years = req.min_years
        max_years = req.max_years
        level = req.level

        if min_years is None:
            # Only seniority level is mentioned e.g. "Senior" or "Lead"
            meets = True
            score = 100.0
            explanation = f"Position targets {level or 'unspecified'} seniority level."
            return ExperienceMatchResult(
                score=score,
                candidate_years=cand_years,
                required_min_years=None,
                required_max_years=max_years,
                seniority_level=level,
                meets_requirement=meets,
                explanation=explanation,
            )

        if cand_years is None:
            # Candidate experience could not be reliably parsed from dates
            # Check number of listed experience positions as fallback
            num_roles = len(resume.experience)
            if num_roles >= 3 and min_years <= 5:
                cand_years = float(num_roles * 1.5)
            elif num_roles > 0:
                cand_years = float(num_roles * 1.0)
            else:
                cand_years = 0.0

        # Calculate experience match score
        if cand_years >= min_years:
            score = 100.0
            meets = True
            explanation = f"Candidate has approximately {cand_years:.1f} years of experience, meeting the required {min_years:.1f}+ years."
        else:
            # Proportional score (e.g. 2 yrs on 4 yr requirement = 50%)
            ratio = cand_years / min_years
            score = max(20.0, round(ratio * 100.0, 1))
            meets = False
            explanation = f"Candidate has approximately {cand_years:.1f} years of experience, which is below the required {min_years:.1f}+ years."

        return ExperienceMatchResult(
            score=max(0.0, min(100.0, score)),
            candidate_years=cand_years,
            required_min_years=min_years,
            required_max_years=max_years,
            seniority_level=level,
            meets_requirement=meets,
            explanation=explanation,
        )


_experience_matcher = None


def get_experience_matcher() -> ExperienceMatcher:
    """Singleton getter for ExperienceMatcher."""
    global _experience_matcher
    if _experience_matcher is None:
        _experience_matcher = ExperienceMatcher()
    return _experience_matcher
