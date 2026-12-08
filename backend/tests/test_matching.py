"""Comprehensive test suite for Phase 4 Hybrid Resume-Job Matching Engine."""

import pytest
from app.schemas.matching import MatchLevel, RecommendationType
from app.schemas.profile import (
    ContactInfo,
    EducationItem,
    EducationRequirement,
    ExperienceItem,
    ExperienceRequirement,
    JobProfileResponse,
    ProjectItem,
    ResumeProfileResponse,
    SkillItem,
)
from app.services.matching import (
    get_education_matcher,
    get_experience_matcher,
    get_explanation_engine,
    get_keyword_matcher,
    get_matching_engine,
    get_semantic_matcher,
    get_skill_matcher,
    get_tfidf_matcher,
    match_resume_to_job,
)
from app.services.matching.scoring import (
    calculate_score_breakdown,
    compute_overall_score,
    determine_match_level,
)


@pytest.fixture
def sample_resume():
    """Standard fixture for candidate profile."""
    return ResumeProfileResponse(
        filename="alex_resume.pdf",
        contact=ContactInfo(name="Alex Mercer", email="alex@example.com"),
        summary="Senior Backend Engineer with 5+ years of experience building Python and distributed systems.",
        skills=[
            SkillItem(name="Python", canonical_name="Python", category="Programming Language"),
            SkillItem(name="FastAPI", canonical_name="FastAPI", category="Framework & Library"),
            SkillItem(name="PostgreSQL", canonical_name="PostgreSQL", category="Database"),
            SkillItem(name="Redis", canonical_name="Redis", category="Database"),
            SkillItem(name="Docker", canonical_name="Docker", category="Cloud & DevOps"),
            SkillItem(name="React", canonical_name="React", category="Framework & Library"),
            SkillItem(name="Git", canonical_name="Git", category="Developer Tools"),
            SkillItem(name="Leadership", canonical_name="Leadership", category="Soft Skill"),
        ],
        education=[
            EducationItem(
                degree="Bachelor's Degree",
                field_of_study="Computer Science",
                institution="University of Washington",
                end_date="2019",
                gpa="3.9 / 4.0",
            )
        ],
        experience=[
            ExperienceItem(
                role="Senior Software Engineer",
                company="TechScale Inc",
                start_date="2021",
                end_date="Present",
                is_current=True,
                duration="3.5 yrs",
                responsibilities=[
                    "Built microservices with FastAPI and PostgreSQL",
                    "Orchestrated Docker containers and Redis caching",
                ],
                technologies=["FastAPI", "PostgreSQL", "Docker", "Redis"],
            ),
            ExperienceItem(
                role="Software Developer",
                company="StartupLabs",
                start_date="2019",
                end_date="2021",
                is_current=False,
                duration="2.0 yrs",
                responsibilities=["Developed RESTful APIs in Python"],
                technologies=["Python", "SQL"],
            ),
        ],
        projects=[
            ProjectItem(
                name="CloudPlatform",
                description="Cloud management microservices in FastAPI",
                technologies=["FastAPI", "Docker", "PostgreSQL"],
                link=None,
            )
        ],
        total_years_experience=5.5,
        raw_sections={"skills": "Python, FastAPI, PostgreSQL, Docker", "experience": "Senior Software Engineer"},
    )


@pytest.fixture
def sample_job():
    """Standard fixture for job description profile."""
    return JobProfileResponse(
        filename="backend_jd",
        title="Senior Python Backend Engineer",
        company="CloudScale AI",
        summary="Seeking a Senior Python Backend Engineer with strong distributed systems experience.",
        required_skills=[
            SkillItem(name="Python", canonical_name="Python", category="Programming Language"),
            SkillItem(name="FastAPI", canonical_name="FastAPI", category="Framework & Library"),
            SkillItem(name="PostgreSQL", canonical_name="PostgreSQL", category="Database"),
            SkillItem(name="Docker", canonical_name="Docker", category="Cloud & DevOps"),
            SkillItem(name="Kubernetes", canonical_name="Kubernetes", category="Cloud & DevOps"),
        ],
        preferred_skills=[
            SkillItem(name="Redis", canonical_name="Redis", category="Database"),
            SkillItem(name="React", canonical_name="React", category="Framework & Library"),
            SkillItem(name="AWS", canonical_name="AWS", category="Cloud & DevOps"),
        ],
        soft_skills=["Leadership", "Communication"],
        experience_requirements=ExperienceRequirement(
            min_years=4.0,
            max_years=8.0,
            level="Senior",
            raw_mention="4+ years of software engineering experience",
        ),
        education_requirements=EducationRequirement(
            degree_level="Bachelor's Degree",
            fields=["Computer Science", "Software Engineering"],
            raw_mention="Bachelor's in Computer Science",
        ),
        responsibilities=[
            "Design and maintain scalable RESTful APIs with Python and FastAPI",
            "Optimize PostgreSQL and Redis database performance",
            "Deploy containers with Docker and Kubernetes",
        ],
        keywords=["microservices", "restful apis", "distributed systems", "ci/cd"],
        raw_sections={"requirements": "Python, FastAPI, Docker, Kubernetes"},
    )


class TestSkillMatcher:
    """Tests for structured skill matching and partial matches."""

    def test_skill_match_coverage(self, sample_resume, sample_job):
        matcher = get_skill_matcher()
        res = matcher.match_skills(sample_resume, sample_job)

        matched_req = [s.canonical_name for s in res.matched_required_skills]
        missing_req = [s.canonical_name for s in res.missing_required_skills]

        assert "Python" in matched_req
        assert "FastAPI" in matched_req
        assert "PostgreSQL" in matched_req
        assert "Docker" in matched_req
        assert "Kubernetes" in missing_req

        assert res.required_coverage_pct >= 80.0
        assert res.score >= 75.0

    def test_skill_match_zero_requirements(self, sample_resume):
        matcher = get_skill_matcher()
        empty_job = JobProfileResponse(required_skills=[], preferred_skills=[])
        res = matcher.match_skills(sample_resume, empty_job)

        assert res.score == 100.0
        assert res.required_coverage_pct == 100.0


class TestTfidfMatcher:
    """Tests for classical TF-IDF cosine similarity."""

    def test_tfidf_identical_text(self):
        matcher = get_tfidf_matcher()
        text = "Software Engineer with Python, FastAPI, Docker, and PostgreSQL experience building REST APIs."
        raw_sim, score = matcher.calculate_similarity(text, text)

        assert raw_sim >= 0.99
        assert score >= 99.0

    def test_tfidf_unrelated_text(self):
        matcher = get_tfidf_matcher()
        text_a = "Senior Chef specializing in Italian pasta, culinary baking, and pastry design."
        text_b = "Kubernetes DevOps engineer managing AWS cloud infrastructure and Terraform modules."
        raw_sim, score = matcher.calculate_similarity(text_a, text_b)

        assert score <= 10.0


class TestSemanticMatcher:
    """Tests for dense semantic embeddings similarity."""

    def test_semantic_similarity_related(self, sample_resume, sample_job):
        matcher = get_semantic_matcher()
        raw_sim, score = matcher.calculate_similarity(sample_resume, sample_job)

        # Related software engineering profiles should exhibit strong semantic similarity
        assert score >= 50.0
        assert score <= 100.0


class TestExperienceMatcher:
    """Tests for experience criteria evaluation."""

    def test_meets_experience_requirement(self, sample_resume, sample_job):
        matcher = get_experience_matcher()
        res = matcher.match_experience(sample_resume, sample_job)

        assert res.meets_requirement is True
        assert res.score == 100.0
        assert res.candidate_years == 5.5

    def test_below_experience_requirement(self, sample_resume):
        matcher = get_experience_matcher()
        high_exp_job = JobProfileResponse(
            experience_requirements=ExperienceRequirement(min_years=10.0, level="Lead")
        )
        res = matcher.match_experience(sample_resume, high_exp_job)

        assert res.meets_requirement is False
        assert res.score < 100.0


class TestEducationMatcher:
    """Tests for educational criteria evaluation."""

    def test_meets_education_requirement(self, sample_resume, sample_job):
        matcher = get_education_matcher()
        res = matcher.match_education(sample_resume, sample_job)

        assert res.meets_requirement is True
        assert res.score == 100.0

    def test_lower_degree_than_required(self, sample_resume):
        matcher = get_education_matcher()
        phd_job = JobProfileResponse(
            education_requirements=EducationRequirement(
                degree_level="Doctorate / Ph.D.",
                fields=["Computer Science"],
            )
        )
        res = matcher.match_education(sample_resume, phd_job)

        assert res.meets_requirement is False
        assert res.score < 100.0


class TestKeywordMatcher:
    """Tests for domain keyword coverage."""

    def test_keyword_coverage(self, sample_resume, sample_job):
        matcher = get_keyword_matcher()
        res = matcher.match_keywords(sample_resume, sample_job)

        assert res.score > 0.0
        assert len(res.matched_keywords) + len(res.missing_keywords) > 0


class TestScoringAndWeights:
    """Tests for weighted score aggregation, bounds, and safety."""

    def test_score_breakdown_weights(self):
        breakdown = calculate_score_breakdown(
            skills_score=100.0,
            semantic_score=100.0,
            tfidf_score=100.0,
            experience_score=100.0,
            education_score=100.0,
            keyword_score=100.0,
        )
        overall = compute_overall_score(breakdown)

        assert overall == 100.0
        assert breakdown.skills_weighted == 35.0
        assert breakdown.semantic_weighted == 25.0
        assert breakdown.tfidf_weighted == 20.0
        assert breakdown.experience_weighted == 10.0
        assert breakdown.education_weighted == 5.0
        assert breakdown.keyword_weighted == 5.0

    def test_score_bounds_and_safety(self):
        breakdown = calculate_score_breakdown(
            skills_score=float("nan"),
            semantic_score=-50.0,
            tfidf_score=150.0,
            experience_score=float("inf"),
            education_score=80.0,
            keyword_score=60.0,
        )
        overall = compute_overall_score(breakdown)

        assert 0.0 <= overall <= 100.0
        assert determine_match_level(overall) in list(MatchLevel)


class TestFullHybridEngine:
    """Tests for complete hybrid matching pipeline."""

    def test_full_match_pipeline(self, sample_resume, sample_job):
        engine = get_matching_engine()
        result = engine.match(sample_resume, sample_job)

        assert 0.0 <= result.overall_score <= 100.0
        assert result.match_level in [MatchLevel.STRONG, MatchLevel.EXCELLENT, MatchLevel.MODERATE]
        assert len(result.why_this_score) >= 3
        assert len(result.recommendations) >= 1

        # Check critical recommendation for missing Kubernetes
        rec_titles = [r.title for r in result.recommendations]
        assert any("Kubernetes" in title or "Missing Required" in title for title in rec_titles)
