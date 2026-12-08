"""Pydantic schemas for document processing API."""

from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class ExtractionMetadata(BaseModel):
    """Metadata from document extraction."""

    page_count: Optional[int] = None
    paragraph_count: Optional[int] = None
    character_count: int
    word_count: int
    is_encrypted: Optional[bool] = None
    raw_metadata: dict = Field(default_factory=dict)


class ResumeExtractRequest(BaseModel):
    """Request schema for resume extraction (file upload handled separately)."""

    normalize: bool = True


class ResumeExtractResponse(BaseModel):
    """Response schema for resume extraction."""

    filename: str
    file_type: str
    page_count: int
    paragraph_count: int
    character_count: int
    word_count: int
    text: str
    metadata: ExtractionMetadata


class JobDescriptionExtractRequest(BaseModel):
    """Request schema for job description extraction."""

    text: Optional[str] = None
    normalize: bool = True


class JobDescriptionExtractResponse(BaseModel):
    """Response schema for job description extraction."""

    filename: str
    file_type: str
    page_count: int
    paragraph_count: int
    character_count: int
    word_count: int
    text: str
    metadata: ExtractionMetadata


class ErrorResponse(BaseModel):
    """Standard error response."""

    model_config = ConfigDict(extra="allow")

    error: str
    error_code: str
    detail: Optional[str] = None
    allowed_types: Optional[List[str]] = None
    max_size_mb: Optional[int] = None


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str
    environment: str
    service: str


class DetailedHealthResponse(HealthResponse):
    """Detailed health check response."""

    database: str = "not_configured"
    embedding_model: str
    cors_origins: List[str]