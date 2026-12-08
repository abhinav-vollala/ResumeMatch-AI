"""Dense semantic similarity engine using local SentenceTransformer embeddings."""

from typing import Optional, Tuple
import numpy as np
from app.core.logging import get_logger
from app.schemas.profile import JobProfileResponse, ResumeProfileResponse

logger = get_logger(__name__)

# Lightweight, fast, high-performance 384-dimensional sentence embedding model
DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


class SemanticMatcher:
    """Computes dense vector semantic similarity between resume and job profiles."""

    def __init__(self, model_name: str = DEFAULT_EMBEDDING_MODEL):
        self.model_name = model_name
        self._model = None
        self._is_available = True

    def _get_model(self):
        """Lazy loader for SentenceTransformer model to avoid cold-start lag."""
        if self._model is None and self._is_available:
            try:
                from sentence_transformers import SentenceTransformer
                logger.info("loading_semantic_embedding_model", model=self.model_name)
                self._model = SentenceTransformer(self.model_name)
                logger.info("semantic_embedding_model_ready", model=self.model_name)
            except Exception as e:
                logger.warning("semantic_embedding_model_load_failed", error=str(e))
                self._is_available = False
                self._model = None
        return self._model

    def calculate_similarity(
        self,
        resume: ResumeProfileResponse,
        job: JobProfileResponse,
    ) -> Tuple[float, float]:
        """
        Computes dense semantic cosine similarity between resume and job profiles.

        Returns:
            Tuple of (raw_cosine_similarity, normalized_score_0_to_100)
        """
        resume_text = self._build_resume_text(resume)
        job_text = self._build_job_text(job)

        if not resume_text.strip() or not job_text.strip():
            return 0.0, 0.0

        model = self._get_model()
        if model is None:
            # Fallback if sentence-transformers failed to load:
            # We return 0.0 to indicate semantic component could not compute
            return 0.0, 0.0

        try:
            embeddings = model.encode([resume_text, job_text], normalize_embeddings=True)
            u, v = embeddings[0], embeddings[1]

            # Cosine similarity of normalized vectors is the dot product
            raw_cosine = float(np.dot(u, v))

            # Safety bounds [-1.0, 1.0] -> [0.0, 1.0]
            bounded_cosine = max(0.0, min(1.0, raw_cosine))

            # Semantic similarity for domain texts typically spans [0.35, 0.90]
            # Normalize to an intuitive 0-100 scale:
            normalized_score = round(bounded_cosine * 100.0, 1)

            return bounded_cosine, normalized_score

        except Exception as e:
            logger.error("semantic_similarity_computation_failed", error=str(e))
            return 0.0, 0.0

    def _build_resume_text(self, resume: ResumeProfileResponse) -> str:
        """Assembles high-signal content chunks from the resume."""
        chunks = []

        if resume.summary:
            chunks.append(f"Summary: {resume.summary}")

        # Top skills
        skill_names = [s.canonical_name for s in resume.skills]
        if skill_names:
            chunks.append(f"Skills: {', '.join(skill_names)}")

        # Experience roles and responsibilities
        for exp in resume.experience:
            role_desc = f"Role: {exp.role or ''} at {exp.company or ''}"
            bullets = " ".join(exp.responsibilities[:3])
            techs = f"Technologies: {', '.join(exp.technologies)}" if exp.technologies else ""
            chunks.append(f"{role_desc}. {bullets} {techs}".strip())

        # Projects
        for proj in resume.projects:
            bullets = " ".join(proj.bullet_points[:4]) if proj.bullet_points else ""
            techs = f"Technologies: {', '.join(proj.technologies)}" if proj.technologies else ""
            proj_desc = f"Project {proj.name}: {proj.description or ''}. {bullets} {techs}".strip()
            chunks.append(proj_desc)

        return "\n".join(chunks)

    def _build_job_text(self, job: JobProfileResponse) -> str:
        """Assembles high-signal content chunks from the job description."""
        chunks = []

        if job.title:
            chunks.append(f"Job Title: {job.title}")

        if job.summary:
            chunks.append(f"Overview: {job.summary}")

        # Required & preferred skills
        req_skills = [s.canonical_name for s in job.required_skills]
        if req_skills:
            chunks.append(f"Required Skills: {', '.join(req_skills)}")

        pref_skills = [s.canonical_name for s in job.preferred_skills]
        if pref_skills:
            chunks.append(f"Preferred Skills: {', '.join(pref_skills)}")

        # Responsibilities
        if job.responsibilities:
            chunks.append(f"Responsibilities: {' '.join(job.responsibilities[:5])}")

        # Qualifications
        if job.required_qualifications:
            chunks.append(f"Qualifications: {' '.join(job.required_qualifications)}")

        return "\n".join(chunks)


_semantic_matcher = None


def get_semantic_matcher() -> SemanticMatcher:
    """Singleton getter for SemanticMatcher."""
    global _semantic_matcher
    if _semantic_matcher is None:
        _semantic_matcher = SemanticMatcher()
    return _semantic_matcher
