"""Internal domain models and enums for information extraction."""

from enum import Enum


class SkillCategory(str, Enum):
    """Canonical categories for technical and soft skills."""

    PROGRAMMING_LANGUAGE = "Programming Language"
    FRAMEWORK = "Framework & Library"
    DATABASE = "Database"
    CLOUD_DEVOPS = "Cloud & DevOps"
    AI_ML = "AI / ML & Data Science"
    DEVELOPER_TOOLS = "Developer Tools"
    SOFT_SKILL = "Soft Skill"
    OTHER = "Other Technical Skill"


class SectionType(str, Enum):
    """Normalized section types in resumes and job descriptions."""

    CONTACT = "contact"
    SUMMARY = "summary"
    SKILLS = "skills"
    EXPERIENCE = "experience"
    EDUCATION = "education"
    PROJECTS = "projects"
    CERTIFICATIONS = "certifications"
    ACHIEVEMENTS = "achievements"
    PUBLICATIONS = "publications"
    RESPONSIBILITIES = "responsibilities"
    REQUIREMENTS = "requirements"
    PREFERRED = "preferred"
    BENEFITS = "benefits"
    MISC = "misc"


class SeniorityLevel(str, Enum):
    """Seniority level classifications."""

    ENTRY = "Entry Level / Junior"
    MID = "Mid Level"
    SENIOR = "Senior"
    LEAD = "Lead / Principal"
    MANAGER = "Management / Director"
    EXECUTIVE = "Executive"
