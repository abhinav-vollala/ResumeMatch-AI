"""Pydantic schemas for Phase 3 structured information extraction."""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class ContactInfo(BaseModel):
    """Extracted candidate contact details."""

    name: Optional[str] = Field(None, description="Candidate full name")
    email: Optional[str] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    linkedin: Optional[str] = Field(None, description="LinkedIn profile URL")
    github: Optional[str] = Field(None, description="GitHub profile URL")
    portfolio: Optional[str] = Field(None, description="Personal portfolio or website URL")
    location: Optional[str] = Field(None, description="City / State / Country location")


class SkillItem(BaseModel):
    """Individual extracted skill with classification and evidence provenance."""

    name: str = Field(..., description="Skill name as detected in text")
    canonical_name: str = Field(..., description="Normalized standard skill name")
    category: str = Field(..., description="Skill category e.g. Programming Language, Framework, Cloud")
    source_section: Optional[str] = Field(None, description="Section or project where skill was discovered")
    evidence_snippet: Optional[str] = Field(None, description="Surrounding text or bullet providing concrete evidence for this skill")
    match_type: str = Field("explicit", description="How the skill was detected: 'explicit' (direct alias) or 'inferred' (semantic/related-concept match)")


class CategorizedSkills(BaseModel):
    """Categorized groupings of extracted skills."""

    programming_languages: List[str] = Field(default_factory=list)
    frameworks_and_libraries: List[str] = Field(default_factory=list)
    databases: List[str] = Field(default_factory=list)
    cloud_and_devops: List[str] = Field(default_factory=list)
    ai_and_ml: List[str] = Field(default_factory=list)
    developer_tools: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    other: List[str] = Field(default_factory=list)


class EducationItem(BaseModel):
    """Extracted education record."""

    degree: Optional[str] = Field(None, description="Degree name e.g. B.Tech, B.S., Master of Science")
    field_of_study: Optional[str] = Field(None, description="Major / Specialization e.g. Computer Science")
    institution: Optional[str] = Field(None, description="University / College / School name")
    start_date: Optional[str] = Field(None, description="Start date / year")
    end_date: Optional[str] = Field(None, description="End date / Graduation year or 'Present'")
    gpa: Optional[str] = Field(None, description="GPA or CGPA score if specified")


class ExperienceItem(BaseModel):
    """Extracted work experience record."""

    role: Optional[str] = Field(None, description="Job title / Designation")
    company: Optional[str] = Field(None, description="Company / Organization name")
    location: Optional[str] = Field(None, description="Work location")
    start_date: Optional[str] = Field(None, description="Start date")
    end_date: Optional[str] = Field(None, description="End date or 'Present'")
    is_current: bool = Field(False, description="Whether this is the current role")
    duration: Optional[str] = Field(None, description="Calculated duration string")
    responsibilities: List[str] = Field(default_factory=list, description="Key bullet points / achievements")
    technologies: List[str] = Field(default_factory=list, description="Technologies detected in role description")


class ProjectItem(BaseModel):
    """Extracted project record."""

    name: str = Field(..., description="Project title")
    description: Optional[str] = Field(None, description="Project summary / description")
    bullet_points: List[str] = Field(default_factory=list, description="Project bullet points")
    technologies: List[str] = Field(default_factory=list, description="Technologies used in the project")
    link: Optional[str] = Field(None, description="Project URL / GitHub link")


class CertificationItem(BaseModel):
    """Extracted certification record."""

    name: str = Field(..., description="Certification title")
    issuer: Optional[str] = Field(None, description="Issuing organization e.g. AWS, Microsoft, Coursera")
    issue_date: Optional[str] = Field(None, description="Issue date / Year")
    credential_id: Optional[str] = Field(None, description="Credential ID or verification link")


class ResumeProfileResponse(BaseModel):
    """Complete structured profile extracted from a resume."""

    filename: str = Field(..., description="Source resume filename")
    contact: ContactInfo = Field(default_factory=ContactInfo)
    summary: Optional[str] = Field(None, description="Professional summary / objective")
    skills: List[SkillItem] = Field(default_factory=list, description="Flat list of extracted skills")
    categorized_skills: CategorizedSkills = Field(default_factory=CategorizedSkills)
    education: List[EducationItem] = Field(default_factory=list)
    experience: List[ExperienceItem] = Field(default_factory=list)
    projects: List[ProjectItem] = Field(default_factory=list)
    certifications: List[CertificationItem] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
    total_years_experience: Optional[float] = Field(None, description="Estimated total years of work experience")
    raw_sections: Dict[str, str] = Field(default_factory=dict, description="Segmented text by detected section")


class ExperienceRequirement(BaseModel):
    """Experience criteria extracted from a job description."""

    min_years: Optional[float] = Field(None, description="Minimum years of experience required")
    max_years: Optional[float] = Field(None, description="Maximum years of experience mentioned")
    level: Optional[str] = Field(None, description="Seniority level e.g. Entry, Mid, Senior, Lead")
    raw_mention: Optional[str] = Field(None, description="Original text mentioning experience requirements")


class EducationRequirement(BaseModel):
    """Education criteria extracted from a job description."""

    degree_level: Optional[str] = Field(None, description="Required degree level e.g. Bachelor's, Master's, PhD")
    fields: List[str] = Field(default_factory=list, description="Fields of study e.g. Computer Science, Electrical Eng")
    raw_mention: Optional[str] = Field(None, description="Original education requirement snippet")


class SkillAlternativeGroup(BaseModel):
    """Group of alternative skills (e.g., 'Tableau or Power BI', 'Python or R')."""

    name: str = Field(..., description="Human-readable group name e.g. 'Tableau or Power BI'")
    skills: List[SkillItem] = Field(..., description="Alternative skills in this group")
    is_required: bool = Field(True, description="Whether satisfying one of these is required or preferred")
    raw_text: Optional[str] = Field(None, description="Original text snippet defining the alternative")


class JobProfileResponse(BaseModel):
    """Complete structured profile extracted from a job description."""

    filename: Optional[str] = Field(None, description="Source filename or 'text_input'")
    title: Optional[str] = Field(None, description="Extracted job title")
    company: Optional[str] = Field(None, description="Extracted hiring company name")
    summary: Optional[str] = Field(None, description="Job overview / summary")
    required_skills: List[SkillItem] = Field(default_factory=list, description="Mandatory technical skills")
    preferred_skills: List[SkillItem] = Field(default_factory=list, description="Nice-to-have / preferred skills")
    alternative_skill_groups: List[SkillAlternativeGroup] = Field(default_factory=list, description="Alternative 'OR' skill choices")
    soft_skills: List[str] = Field(default_factory=list, description="Extracted soft / interpersonal skills")
    experience_requirements: Optional[ExperienceRequirement] = Field(None)
    education_requirements: Optional[EducationRequirement] = Field(None)
    responsibilities: List[str] = Field(default_factory=list, description="List of primary job duties")
    required_qualifications: List[str] = Field(default_factory=list, description="Explicit required qualification bullets")
    preferred_qualifications: List[str] = Field(default_factory=list, description="Explicit preferred qualification bullets")
    tools_and_technologies: List[str] = Field(default_factory=list, description="All tools, libraries, tech keywords")
    keywords: List[str] = Field(default_factory=list, description="Important domain phrases & terms")
    raw_sections: Dict[str, str] = Field(default_factory=dict, description="Segmented text by section")

