"""Comprehensive test suite for Phase 3 Structured Information Extraction."""

import pytest
from app.services.information_extraction import (
    extract_job_profile,
    extract_resume_profile,
    get_job_extractor,
    get_resume_extractor,
    get_skill_extractor,
)
from app.services.information_extraction.models import SkillCategory
from app.services.information_extraction.normalizer import (
    extract_candidate_name,
    extract_date_range,
    extract_links,
    standardize_degree,
)
from app.services.information_extraction.section_parser import get_section_parser


class TestSkillNormalization:
    """Tests for skill alias normalization and category mapping."""

    def test_canonical_alias_normalization(self):
        extractor = get_skill_extractor()
        sample_text = (
            "Experience with k8s, Postgres, JS, and ReactJS. Also used Scikit learn and PyTorch."
        )
        skills = extractor.extract_skills(sample_text)
        canonical_names = {s.canonical_name for s in skills}

        assert "Kubernetes" in canonical_names  # 'k8s' -> 'Kubernetes'
        assert "PostgreSQL" in canonical_names  # 'Postgres' -> 'PostgreSQL'
        assert "JavaScript" in canonical_names  # 'JS' -> 'JavaScript'
        assert "React" in canonical_names  # 'ReactJS' -> 'React'
        assert "Scikit-Learn" in canonical_names  # 'Scikit learn' -> 'Scikit-Learn'
        assert "PyTorch" in canonical_names

    def test_short_and_symbolic_tokens(self):
        extractor = get_skill_extractor()
        sample_text = "Proficient in C++, C#, and .NET Core. Familiar with Go lang and R."
        skills = extractor.extract_skills(sample_text)
        canonical_names = {s.canonical_name for s in skills}

        assert "C++" in canonical_names
        assert "C#" in canonical_names
        assert ".NET" in canonical_names
        assert "Go" in canonical_names

    def test_skill_categorization(self):
        extractor = get_skill_extractor()
        sample_text = (
            "Python, FastAPI, PostgreSQL, Docker, AWS, PyTorch, Git, Leadership, Problem Solving"
        )
        skills = extractor.extract_skills(sample_text)
        cat = extractor.categorize_skills(skills)

        assert "Python" in cat.programming_languages
        assert "FastAPI" in cat.frameworks_and_libraries
        assert "PostgreSQL" in cat.databases
        assert "Docker" in cat.cloud_and_devops or "AWS" in cat.cloud_and_devops
        assert "PyTorch" in cat.ai_and_ml
        assert "Git" in cat.developer_tools
        assert "Leadership" in cat.soft_skills or "Problem Solving" in cat.soft_skills


class TestSectionDetection:
    """Tests for section boundary identification with heading variations."""

    def test_various_section_headings(self):
        parser = get_section_parser()
        resume_text = """John Doe
john@example.com

Core Competencies
• Python, React, SQL, Docker

Professional Background
Software Engineer | Acme Corp
2020 - Present
• Built microservices using FastAPI

Academic Background
B.Tech in Computer Science
XYZ Institute of Technology
2016 - 2020

Key Projects
ResumeMatch AI | FastAPI, Next.js
• Built AI resume matcher
"""
        sections = parser.parse_sections(resume_text)

        assert "skills" in sections
        assert "Python" in sections["skills"]
        assert "experience" in sections
        assert "Acme Corp" in sections["experience"]
        assert "education" in sections
        assert "Computer Science" in sections["education"]
        assert "projects" in sections
        assert "ResumeMatch AI" in sections["projects"]


class TestNormalizers:
    """Tests for date, link, and name normalizers."""

    def test_extract_date_range_standard(self):
        start, end, is_current, duration = extract_date_range("Jan 2020 - Present")
        assert "2020" in start
        assert end == "Present"
        assert is_current is True
        assert duration is not None
        assert duration >= 1.0

    def test_extract_date_range_closed(self):
        start, end, is_current, duration = extract_date_range("05/2018 – 05/2021")
        assert "2018" in start
        assert "2021" in end
        assert is_current is False
        assert duration == 3.0

    def test_degree_standardization(self):
        assert standardize_degree("B.Tech in Computer Science") == "Bachelor's Degree"
        assert standardize_degree("Master of Science in Artificial Intelligence") == "Master's Degree"
        assert standardize_degree("Ph.D. in Robotics") == "Doctorate / Ph.D."

    def test_extract_links(self):
        text = "Profiles: linkedin.com/in/johndoe and github.com/johndoe and portfolio: johndoe.dev"
        li, gh, pf = extract_links(text)
        assert li == "https://linkedin.com/in/johndoe"
        assert gh == "https://github.com/johndoe"
        assert pf == "https://johndoe.dev"

    def test_candidate_name_extraction(self):
        text = "Alex Johnson\nalex@example.com | (555) 019-2834\nSan Francisco, CA"
        name = extract_candidate_name(text, "alex@example.com")
        assert name == "Alex Johnson"


class TestResumeExtraction:
    """Tests for full resume structured extraction pipeline."""

    def test_full_resume_extraction(self):
        resume_text = """Jane Smith
jane.smith@example.com | +1 (555) 234-5678 | San Francisco, CA
https://linkedin.com/in/janesmith | https://github.com/janesmith

Summary
Passionate Senior Full Stack Engineer with 6+ years of experience building distributed systems.

Technical Skills
Languages: Python, TypeScript, SQL, Go
Frameworks: FastAPI, React, Next.js, Django
Databases & Cloud: PostgreSQL, Redis, AWS, Docker, Kubernetes

Professional Experience
Senior Software Engineer | TechCorp Inc
Jan 2021 - Present
• Designed and deployed scalable REST APIs with FastAPI and PostgreSQL
• Reduced latency by 40% using Redis caching and Docker containerization

Software Developer | StartupXYZ
Jun 2018 - Dec 2020
• Developed frontend dashboards with React and TypeScript

Education
Bachelor of Science in Computer Science
University of California, Berkeley
2014 - 2018
GPA: 3.85 / 4.0

Projects
CloudMonitor | Python, AWS, Docker
• Real-time infrastructure monitoring dashboard
• https://github.com/janesmith/cloudmonitor

Certifications
AWS Certified Solutions Architect (2022)
"""
        profile = extract_resume_profile(resume_text, "jane_resume.pdf")

        assert profile.filename == "jane_resume.pdf"
        assert profile.contact.name == "Jane Smith"
        assert profile.contact.email == "jane.smith@example.com"
        assert profile.contact.phone is not None
        assert profile.contact.linkedin == "https://linkedin.com/in/janesmith"
        assert profile.contact.github == "https://github.com/janesmith"

        # Check skills
        skill_names = {s.canonical_name for s in profile.skills}
        assert "Python" in skill_names
        assert "FastAPI" in skill_names
        assert "React" in skill_names
        assert "PostgreSQL" in skill_names
        assert "Kubernetes" in skill_names

        # Check education
        assert len(profile.education) >= 1
        edu = profile.education[0]
        assert edu.degree == "Bachelor's Degree"
        assert "Berkeley" in edu.institution or "California" in edu.institution
        assert edu.gpa is not None

        # Check experience
        assert len(profile.experience) >= 2
        exp1 = profile.experience[0]
        assert exp1.is_current is True
        assert "FastAPI" in exp1.technologies or "PostgreSQL" in exp1.technologies

        # Check projects
        assert len(profile.projects) >= 1
        assert "CloudMonitor" in profile.projects[0].name

        # Check certifications
        assert len(profile.certifications) >= 1
        assert "AWS" in profile.certifications[0].name

        # Total experience
        assert profile.total_years_experience is not None
        assert profile.total_years_experience >= 5.0


class TestJobExtraction:
    """Tests for job description structured requirements extraction."""

    def test_full_job_extraction(self):
        jd_text = """Job Title: Senior Backend Engineer
Company: CloudScale AI

About the Role
We are seeking a Senior Backend Engineer to design, build, and maintain high-performance microservices.

Responsibilities
• Architect and maintain RESTful APIs and event-driven data pipelines
• Collaborate with frontend engineers to integrate GraphQL and REST endpoints
• Mentor junior engineers and lead system architecture reviews

Required Qualifications
• 5+ years of software engineering experience with Python or Go
• Strong proficiency with PostgreSQL, Redis, and distributed systems
• Solid experience with Docker, Kubernetes, and AWS (EC2, S3, RDS)
• Bachelor's degree in Computer Science or equivalent practical experience

Preferred Qualifications
• Experience with FastAPI or Django
• Knowledge of Machine Learning pipelines or PyTorch is a plus
• Experience with CI/CD automation using GitHub Actions
"""
        profile = extract_job_profile(jd_text, "job_description")

        assert profile.title == "Senior Backend Engineer"
        assert profile.company == "CloudScale AI"

        # Check required vs preferred skills
        req_skill_names = {s.canonical_name for s in profile.required_skills}
        pref_skill_names = {s.canonical_name for s in profile.preferred_skills}

        assert "Python" in req_skill_names or "PostgreSQL" in req_skill_names or "Docker" in req_skill_names
        assert "FastAPI" in pref_skill_names or "PyTorch" in pref_skill_names or "GitHub Actions" in pref_skill_names

        # Check experience requirements
        assert profile.experience_requirements is not None
        assert profile.experience_requirements.min_years == 5.0
        assert "Senior" in profile.experience_requirements.level

        # Check education requirements
        assert profile.education_requirements is not None
        assert profile.education_requirements.degree_level == "Bachelor's Degree"

        # Check responsibilities
        assert len(profile.responsibilities) >= 2


class TestResilienceAndEdgeCases:
    """Tests for empty inputs, short documents, and missing sections."""

    def test_empty_resume_text(self):
        profile = extract_resume_profile("", "empty.pdf")
        assert profile.filename == "empty.pdf"
        assert profile.skills == []
        assert profile.education == []
        assert profile.experience == []

    def test_empty_job_text(self):
        profile = extract_job_profile("", "empty_jd")
        assert profile.filename == "empty_jd"
        assert profile.required_skills == []
        assert profile.preferred_skills == []

    def test_resume_without_explicit_sections(self):
        text = "John Doe\njohn@test.com\nI am a Python and React developer with 3 years of experience in SQL."
        profile = extract_resume_profile(text, "minimal.pdf")
        assert profile.contact.name == "John Doe"
        assert profile.contact.email == "john@test.com"
        skill_names = {s.canonical_name for s in profile.skills}
        assert "Python" in skill_names
        assert "React" in skill_names
