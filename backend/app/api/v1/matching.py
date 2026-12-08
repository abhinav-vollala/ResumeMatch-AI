"""Hybrid matching API endpoints for ResumeMatch AI."""

from typing import Optional
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from app.core.logging import get_logger
from app.schemas.document import ErrorResponse
from app.schemas.matching import MatchResultResponse
from app.services.document_parser.exceptions import DocumentProcessingError
from app.services.document_parser.processor import get_document_processor
from app.services.information_extraction import (
    extract_job_profile,
    extract_resume_profile,
)
from app.services.matching import match_resume_to_job

logger = get_logger(__name__)

router = APIRouter(prefix="/matching", tags=["matching"])


def _handle_processing_error(e: DocumentProcessingError) -> HTTPException:
    """Convert document processing exceptions to HTTP exceptions."""
    status_map = {
        "UNSUPPORTED_FILE_TYPE": status.HTTP_400_BAD_REQUEST,
        "FILE_TOO_LARGE": status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
        "EMPTY_FILE": status.HTTP_400_BAD_REQUEST,
        "CORRUPTED_FILE": status.HTTP_422_UNPROCESSABLE_ENTITY,
        "INVALID_FILE_CONTENT": status.HTTP_422_UNPROCESSABLE_ENTITY,
        "EXTRACTION_ERROR": status.HTTP_422_UNPROCESSABLE_ENTITY,
        "DOCUMENT_PROCESSING_ERROR": status.HTTP_500_INTERNAL_SERVER_ERROR,
    }

    http_status = status_map.get(e.error_code, status.HTTP_500_INTERNAL_SERVER_ERROR)

    error_response = ErrorResponse(
        error=e.message,
        error_code=e.error_code,
        detail=e.detail,
        allowed_types=getattr(e, "allowed_types", None),
        max_size_mb=getattr(e, "max_size_mb", None),
    )

    return HTTPException(
        status_code=http_status,
        detail=error_response.model_dump(),
    )


@router.post(
    "/analyze",
    response_model=MatchResultResponse,
    summary="Compute hybrid resume-job compatibility match",
    description="Upload a resume (PDF/DOCX) and provide a job description (text or PDF/DOCX) to compute multi-signal compatibility analysis.",
    responses={
        200: {"description": "Successfully computed hybrid match result"},
        400: {"description": "Bad request - unsupported file type, empty file, or missing input", "model": ErrorResponse},
        413: {"description": "File too large", "model": ErrorResponse},
        422: {"description": "Unprocessable entity - corrupted or invalid file", "model": ErrorResponse},
        500: {"description": "Internal server error", "model": ErrorResponse},
    },
)
async def match_resume_and_job(
    resume_file: UploadFile = File(..., description="Candidate resume (PDF or DOCX)"),
    jd_text: Optional[str] = Form(None, description="Job description text"),
    jd_file: Optional[UploadFile] = File(None, description="Job description document (PDF or DOCX)"),
    normalize: bool = Form(True, description="Whether to normalize extracted text"),
) -> MatchResultResponse:
    """
    Executes end-to-end hybrid matching pipeline:
    1. Parse Resume Document -> Extract Text -> Build ResumeProfile
    2. Parse Job Description -> Extract Text -> Build JobProfile
    3. Run Multi-Signal Matching Engine (Skills, Semantic, TF-IDF, Exp, Edu, Keywords)
    4. Generate Explainability narrative and Actionable Recommendations
    """
    # Validate resume file
    if not resume_file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorResponse(
                error="No resume filename provided",
                error_code="NO_FILENAME",
            ).model_dump(),
        )

    # Validate JD input
    has_jd_text = jd_text is not None and jd_text.strip()
    has_jd_file = jd_file is not None

    if not has_jd_text and not has_jd_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorResponse(
                error="No job description provided",
                error_code="NO_INPUT",
                detail="Provide either 'jd_text' or 'jd_file' parameter",
            ).model_dump(),
        )

    logger.info(
        "matching_analyze_request",
        resume_filename=resume_file.filename,
        has_jd_text=has_jd_text,
        has_jd_file=has_jd_file,
    )

    processor = get_document_processor()

    # 1. Process Resume
    try:
        resume_content = await resume_file.read()
        resume_doc = processor.process_resume(
            filename=resume_file.filename,
            content=resume_content,
            normalize=normalize,
        )
        resume_profile = extract_resume_profile(text=resume_doc.text, filename=resume_doc.filename)
    except DocumentProcessingError as e:
        logger.warning("matching_resume_processing_failed", error_code=e.error_code, detail=e.detail)
        raise _handle_processing_error(e)

    # 2. Process Job Description
    try:
        if has_jd_text:
            jd_doc = processor.process_text(text=jd_text, normalize=normalize)
            jd_source = "text_input"
        else:
            jd_content = await jd_file.read()
            jd_source = jd_file.filename or "job_description"
            jd_doc = processor.process_job_description(
                filename=jd_source,
                content=jd_content,
                normalize=normalize,
            )

        job_profile = extract_job_profile(text=jd_doc.text, filename=jd_source)
    except DocumentProcessingError as e:
        logger.warning("matching_jd_processing_failed", error_code=e.error_code, detail=e.detail)
        raise _handle_processing_error(e)

    # 3. Execute Hybrid Matching Engine
    try:
        match_result = match_resume_to_job(
            resume=resume_profile,
            job=job_profile,
            raw_resume_text=resume_doc.text,
            raw_job_text=jd_doc.text,
        )
        return match_result
    except Exception as e:
        logger.error("matching_engine_failed", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                error="Internal error during compatibility matching",
                error_code="MATCHING_ERROR",
                detail=str(e),
            ).model_dump(),
        )


from pydantic import BaseModel, Field


class MatchTextRequest(BaseModel):
    """Request payload for direct text matching."""

    resume_text: str = Field(..., min_length=10, description="Raw resume text")
    job_text: str = Field(..., min_length=10, description="Raw job description text")
    normalize: bool = Field(True, description="Whether to normalize extracted text")


@router.post(
    "/analyze-text",
    response_model=MatchResultResponse,
    summary="Compute hybrid match from direct text inputs",
    description="Accepts raw resume text and job description text via JSON and executes the complete hybrid matching pipeline.",
)
async def match_resume_and_job_text(
    payload: MatchTextRequest,
) -> MatchResultResponse:
    """JSON text-based matching endpoint."""
    processor = get_document_processor()

    try:
        resume_doc = processor.process_text(text=payload.resume_text, normalize=payload.normalize)
        resume_profile = extract_resume_profile(text=resume_doc.text, filename="text_input")

        jd_doc = processor.process_text(text=payload.job_text, normalize=payload.normalize)
        job_profile = extract_job_profile(text=jd_doc.text, filename="text_input")

        match_result = match_resume_to_job(
            resume=resume_profile,
            job=job_profile,
            raw_resume_text=resume_doc.text,
            raw_job_text=jd_doc.text,
        )
        return match_result
    except Exception as e:
        logger.error("matching_engine_text_failed", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                error="Internal error during compatibility matching",
                error_code="MATCHING_ERROR",
                detail=str(e),
            ).model_dump(),
        )
