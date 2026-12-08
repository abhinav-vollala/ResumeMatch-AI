"""Information extraction service package for ResumeMatch AI."""

from app.schemas.profile import JobProfileResponse, ResumeProfileResponse
from app.services.information_extraction.job_extractor import (
    JobExtractor,
    get_job_extractor,
)
from app.services.information_extraction.models import SectionType, SeniorityLevel, SkillCategory
from app.services.information_extraction.resume_extractor import (
    ResumeExtractor,
    get_resume_extractor,
)
from app.services.information_extraction.skill_extractor import (
    SkillExtractor,
    get_skill_extractor,
)


def extract_resume_profile(text: str, filename: str = "resume.pdf") -> ResumeProfileResponse:
    """Convenience helper to extract structured resume profile from text."""
    extractor = get_resume_extractor()
    return extractor.extract_profile(text=text, filename=filename)


def extract_job_profile(text: str, filename: str = "job_description") -> JobProfileResponse:
    """Convenience helper to extract structured job profile from text."""
    extractor = get_job_extractor()
    return extractor.extract_profile(text=text, filename=filename)


__all__ = [
    "extract_resume_profile",
    "extract_job_profile",
    "get_resume_extractor",
    "get_job_extractor",
    "get_skill_extractor",
    "ResumeExtractor",
    "JobExtractor",
    "SkillExtractor",
    "SkillCategory",
    "SectionType",
    "SeniorityLevel",
]
