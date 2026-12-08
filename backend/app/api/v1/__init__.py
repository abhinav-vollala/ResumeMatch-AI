"""API v1 package initialization."""

from app.api.v1.jobs import router as jobs_router
from app.api.v1.matching import router as matching_router
from app.api.v1.resumes import router as resumes_router

__all__ = ["jobs_router", "matching_router", "resumes_router"]