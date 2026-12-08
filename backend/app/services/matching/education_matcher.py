"""Education matching engine evaluating candidate degrees and majors against job criteria."""

import re
from typing import List, Optional, Tuple
from app.schemas.matching import EducationMatchResult
from app.schemas.profile import JobProfileResponse, ResumeProfileResponse

DEGREE_TIERS = {
    "Doctorate / Ph.D.": 5,
    "Master's Degree": 4,
    "Bachelor's Degree": 3,
    "Associate Degree": 2,
    "High School / Diploma": 1,
}

RELATED_FIELDS_TECH = [
    "computer science",
    "information technology",
    "software engineering",
    "electrical engineering",
    "data science",
    "artificial intelligence",
    "computer engineering",
    "mathematics",
    "statistics",
    "physics",
]


class EducationMatcher:
    """Evaluates candidate educational qualifications against job requirements."""

    def match_education(
        self,
        resume: ResumeProfileResponse,
        job: JobProfileResponse,
    ) -> EducationMatchResult:
        """
        Calculates education compatibility score and explanation.
        """
        edu_req = job.education_requirements

        # If job does not state education requirement -> neutral 100%
        if edu_req is None or (edu_req.degree_level is None and not edu_req.fields):
            highest_degree = resume.education[0].degree if resume.education else None
            field = resume.education[0].field_of_study if resume.education else None
            return EducationMatchResult(
                score=100.0,
                candidate_degree=highest_degree,
                required_degree=None,
                candidate_field=field,
                required_fields=[],
                meets_requirement=True,
                explanation="No specific educational degree required by the position.",
            )

        # Determine candidate's highest degree & field
        cand_degree, cand_field = self._get_candidate_highest_education(resume)
        req_degree = edu_req.degree_level
        req_fields = edu_req.fields

        # Compare degree tiers
        cand_tier = self._get_tier(cand_degree)
        req_tier = self._get_tier(req_degree)

        degree_satisfied = cand_tier >= req_tier

        # Compare fields of study
        field_satisfied = True
        if req_fields and cand_field:
            field_satisfied = self._is_field_related(cand_field, req_fields)

        if degree_satisfied and field_satisfied:
            score = 100.0
            meets = True
            explanation = f"Candidate holds a {cand_degree or 'relevant degree'} in {cand_field or 'a related field'}, meeting all educational requirements."
        elif degree_satisfied and not field_satisfied:
            score = 80.0
            meets = True
            explanation = f"Candidate degree level ({cand_degree}) satisfies requirement ({req_degree}), though field ({cand_field}) differs from preferred ({', '.join(req_fields)})."
        elif cand_tier > 0:
            # Lower tier e.g. Associate when Bachelor's required
            score = max(50.0, round((cand_tier / max(1, req_tier)) * 90.0, 1))
            meets = False
            explanation = f"Candidate degree ({cand_degree}) is below the required {req_degree}."
        else:
            # No degree detected on resume
            score = 50.0
            meets = False
            explanation = f"Position requires a {req_degree}, but no degree was detected on candidate resume."

        return EducationMatchResult(
            score=max(0.0, min(100.0, score)),
            candidate_degree=cand_degree,
            required_degree=req_degree,
            candidate_field=cand_field,
            required_fields=req_fields,
            meets_requirement=meets,
            explanation=explanation,
        )

    def _get_candidate_highest_education(self, resume: ResumeProfileResponse) -> Tuple[Optional[str], Optional[str]]:
        """Finds candidate's highest educational attainment."""
        if not resume.education:
            return None, None

        highest_degree = None
        highest_field = None
        highest_tier = 0

        for edu in resume.education:
            tier = self._get_tier(edu.degree)
            if tier >= highest_tier:
                highest_tier = tier
                highest_degree = edu.degree
                highest_field = edu.field_of_study

        return highest_degree, highest_field

    def _get_tier(self, degree_str: Optional[str]) -> int:
        """Map degree title to numeric tier."""
        if not degree_str:
            return 0
        for name, tier in DEGREE_TIERS.items():
            if name.lower() in degree_str.lower():
                return tier
        # Keyword checks
        if re.search(r"master|ms|mtech|mba", degree_str, re.IGNORECASE):
            return 4
        if re.search(r"bachelor|bs|btech|be", degree_str, re.IGNORECASE):
            return 3
        if re.search(r"phd|doctorate", degree_str, re.IGNORECASE):
            return 5
        return 2

    def _is_field_related(self, cand_field: str, req_fields: List[str]) -> bool:
        """Checks if candidate field is closely related to required fields."""
        cand_clean = cand_field.lower().strip()
        for rf in req_fields:
            rf_clean = rf.lower().strip()
            if rf_clean in cand_clean or cand_clean in rf_clean:
                return True
            # Cross-check tech fields
            if any(tf in cand_clean for tf in RELATED_FIELDS_TECH) and any(tf in rf_clean for tf in RELATED_FIELDS_TECH):
                return True
        return False


_education_matcher = None


def get_education_matcher() -> EducationMatcher:
    """Singleton getter for EducationMatcher."""
    global _education_matcher
    if _education_matcher is None:
        _education_matcher = EducationMatcher()
    return _education_matcher
