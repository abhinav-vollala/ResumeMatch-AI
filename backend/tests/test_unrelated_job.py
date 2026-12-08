"""Regression tests: unrelated jobs, plain "N years of ..." requirements, comma-separated settings."""

from app.core.config import Settings
from app.services.information_extraction.job_extractor import get_job_extractor
from app.services.information_extraction.resume_extractor import get_resume_extractor
from app.services.matching.matcher import match_resume_to_job

RESUME = """Alex Sample
TECHNICAL SKILLS
Languages: Python, JavaScript, SQL
Frameworks: React, FastAPI
"""

CHEF_JOB = """Head Chef
Required: 8 years of kitchen management, menu planning, food safety certification.
Responsibilities: Lead kitchen staff and control food costs.
"""


def test_unrelated_job_scores_low():
    resume = get_resume_extractor().extract_profile(RESUME)
    job = get_job_extractor().extract_profile(CHEF_JOB)

    result = match_resume_to_job(resume, job, RESUME, CHEF_JOB)

    assert result.overall_score < 35
    assert result.score_breakdown.skills_score < 50
    assert not result.experience_analysis.meets_requirement


def test_years_requirement_without_the_word_experience():
    job = get_job_extractor().extract_profile(CHEF_JOB)

    assert job.experience_requirements.min_years == 8


def test_age_is_not_read_as_experience():
    job = get_job_extractor().extract_profile("Applicants need 18 years of age. Skills: Python.")

    assert job.experience_requirements is None or job.experience_requirements.min_years is None


def test_comma_separated_settings_load(monkeypatch):
    monkeypatch.setenv("BACKEND_CORS_ORIGINS", "http://localhost:3000, http://localhost:3001")
    monkeypatch.setenv("ALLOWED_FILE_TYPES", "pdf,docx")

    settings = Settings(_env_file=None)

    assert settings.cors_origins == ["http://localhost:3000", "http://localhost:3001"]
    assert settings.ALLOWED_FILE_TYPES == ["pdf", "docx"]
