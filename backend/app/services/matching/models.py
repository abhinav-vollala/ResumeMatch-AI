"""Internal domain models for the matching engine."""

from typing import Dict, List, NamedTuple, Optional
from app.schemas.matching import (
    EducationMatchResult,
    ExperienceMatchResult,
    KeywordMatchResult,
    MatchLevel,
    MatchResultResponse,
    PartialSkillMatch,
    RecommendationItem,
    RecommendationType,
    ScoreBreakdown,
    SkillMatchResult,
)

# Skill relation graph for partial match detection
SKILL_RELATIONSHIPS: Dict[str, Dict[str, str]] = {
    # If job asks for X and candidate has Y: (candidate_skill -> required_skill)
    "PostgreSQL": {"SQL": "PostgreSQL is an advanced relational SQL database"},
    "MySQL": {"SQL": "MySQL satisfies relational SQL database requirements"},
    "SQLite": {"SQL": "SQLite satisfies relational SQL database requirements"},
    "Oracle Database": {"SQL": "Oracle Database satisfies relational SQL requirements"},
    "Microsoft SQL Server": {"SQL": "MS SQL Server satisfies relational SQL requirements"},
    "FastAPI": {"Python": "FastAPI demonstrates strong Python backend proficiency", "REST API": "FastAPI is a high-performance REST framework"},
    "Django": {"Python": "Django demonstrates advanced Python development experience", "REST API": "Django REST Framework builds RESTful APIs"},
    "Flask": {"Python": "Flask demonstrates Python microservices proficiency"},
    "React": {"JavaScript": "React implies solid JavaScript/frontend proficiency"},
    "Next.js": {"React": "Next.js is the premier React production framework", "JavaScript": "Next.js uses JavaScript/TypeScript"},
    "Vue.js": {"JavaScript": "Vue.js demonstrates frontend JavaScript expertise"},
    "TypeScript": {"JavaScript": "TypeScript is a typed superset of JavaScript"},
    "PyTorch": {"Machine Learning": "PyTorch is a premier Deep Learning / ML framework", "Python": "PyTorch implies Python proficiency"},
    "TensorFlow": {"Machine Learning": "TensorFlow is a premier Deep Learning / ML framework", "Python": "TensorFlow implies Python proficiency"},
    "Scikit-Learn": {"Machine Learning": "Scikit-Learn satisfies core classical ML requirements"},
    "Pandas": {"Data Analysis": "Pandas is the industry standard for data manipulation", "Data Cleaning": "Pandas is widely used for data cleaning and transformation"},
    "Data Preprocessing": {"Data Cleaning": "Data preprocessing encompasses data cleaning and transformation"},
    "Statistical Modeling": {"Statistics": "Statistical modeling applies core statistical methods and theory"},
    "Docker": {"DevOps": "Docker is the foundation of containerization & DevOps"},
    "Kubernetes": {"Docker": "Kubernetes orchestrates Docker containers", "Cloud & DevOps": "Kubernetes satisfies cloud orchestration requirements"},
    "AWS": {"Cloud & DevOps": "AWS is the leading cloud infrastructure platform"},
    "Google Cloud Platform": {"Cloud & DevOps": "GCP satisfies cloud engineering requirements"},
    "Microsoft Azure": {"Cloud & DevOps": "Azure satisfies enterprise cloud requirements"},
}
