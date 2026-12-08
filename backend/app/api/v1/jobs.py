"""Job description extraction API endpoints."""

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from typing import Optional

from app.core.logging import get_logger
from app.schemas.document import (
    ErrorResponse,
    ExtractionMetadata,
    JobDescriptionExtractResponse,
)
from app.schemas.profile import JobProfileResponse
from app.services.document_parser.exceptions import (
    CorruptedFileError,
    DocumentProcessingError,
    EmptyFileError,
    ExtractionError,
    FileTooLargeError,
    InvalidFileContentError,
    UnsupportedFileTypeError,
)
from app.services.document_parser.processor import get_document_processor
from app.services.information_extraction import extract_job_profile

logger = get_logger(__name__)

router = APIRouter(prefix="/jobs", tags=["jobs"])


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
    "/extract",
    response_model=JobDescriptionExtractResponse,
    summary="Extract text from job description",
    description="Provide a job description as text or upload a file (PDF or DOCX) to extract text content with metadata",
    responses={
        200: {"description": "Successfully extracted text from job description"},
        400: {"description": "Bad request - unsupported file type, empty file, or no input", "model": ErrorResponse},
        413: {"description": "File too large", "model": ErrorResponse},
        422: {"description": "Unprocessable entity - corrupted or invalid file", "model": ErrorResponse},
        500: {"description": "Internal server error", "model": ErrorResponse},
    },
)
async def extract_job_description(
    text: Optional[str] = Form(None, description="Job description text"),
    file: Optional[UploadFile] = File(None, description="Job description file (PDF or DOCX)"),
    normalize: bool = Form(True, description="Whether to normalize extracted text"),
) -> JobDescriptionExtractResponse:
    """
    Extract text from a job description.

    Can accept either:
    - Raw text via `text` form field
    - File upload via `file` form field (PDF or DOCX)

    At least one of `text` or `file` must be provided.

    Args:
        text: Job description text (optional if file provided)
        file: Uploaded job description file (optional if text provided)
        normalize: Whether to apply text normalization

    Returns:
        Extracted text with metadata
    """
    # Validate input
    has_text = text is not None and text.strip()
    has_file = file is not None

    if not has_text and not has_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorResponse(
                error="No input provided",
                error_code="NO_INPUT",
                detail="Provide either 'text' or 'file' parameter",
            ).model_dump(),
        )

    logger.info(
        "job_description_extract_request",
        has_text=has_text,
        has_file=has_file,
        file_name=file.filename if has_file else None,
        text_length=len(text) if has_text else 0,
    )

    try:
        processor = get_document_processor()

        if has_text:
            # Process raw text
            result = processor.process_text(text=text, normalize=normalize)
        else:
            # Process uploaded file
            content = await file.read()
            result = processor.process_job_description(
                filename=file.filename or "job_description",
                content=content,
                normalize=normalize,
            )

        return JobDescriptionExtractResponse(
            filename=result.filename,
            file_type=result.file_type,
            page_count=result.page_count,
            paragraph_count=result.paragraph_count,
            character_count=result.character_count,
            word_count=result.word_count,
            text=result.text,
            metadata=ExtractionMetadata(
                page_count=result.page_count,
                paragraph_count=result.paragraph_count,
                character_count=result.character_count,
                word_count=result.word_count,
                raw_metadata=result.raw_metadata or {},
            ),
        )

    except DocumentProcessingError as e:
        logger.warning(
            "job_description_extract_failed",
            error_code=e.error_code,
            detail=e.detail,
        )
        raise _handle_processing_error(e)

    except Exception as e:
        logger.error(
            "job_description_extract_error",
            error=str(e),
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                error="Internal server error during extraction",
                error_code="INTERNAL_ERROR",
                detail=str(e),
            ).model_dump(),
        )


@router.post(
    "/analyze",
    response_model=JobProfileResponse,
    summary="Analyze and extract structured profile from job description",
    description="Provide job description text or document (PDF/DOCX) to extract required & preferred skills, qualifications, and experience",
    responses={
        200: {"description": "Successfully analyzed job description into structured profile"},
        400: {"description": "Bad request - unsupported file type, empty file, or no input", "model": ErrorResponse},
        413: {"description": "File too large", "model": ErrorResponse},
        422: {"description": "Unprocessable entity - corrupted or invalid file", "model": ErrorResponse},
        500: {"description": "Internal server error", "model": ErrorResponse},
    },
)
async def analyze_job_description(
    text: Optional[str] = Form(None, description="Job description text"),
    file: Optional[UploadFile] = File(None, description="Job description file (PDF or DOCX)"),
    normalize: bool = Form(True, description="Whether to apply text normalization"),
) -> JobProfileResponse:
    """
    Extract structured criteria and domain requirements from job description text or document.
    """
    has_text = text is not None and text.strip()
    has_file = file is not None

    if not has_text and not has_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorResponse(
                error="No input provided",
                error_code="NO_INPUT",
                detail="Provide either 'text' or 'file' parameter",
            ).model_dump(),
        )

    logger.info(
        "job_description_analyze_request",
        has_text=has_text,
        has_file=has_file,
        file_name=file.filename if has_file else None,
        text_length=len(text) if has_text else 0,
    )

    try:
        processor = get_document_processor()

        if has_text:
            result = processor.process_text(text=text, normalize=normalize)
            source_filename = "text_input"
        else:
            content = await file.read()
            source_filename = file.filename or "job_description"
            result = processor.process_job_description(
                filename=source_filename,
                content=content,
                normalize=normalize,
            )

        profile = extract_job_profile(text=result.text, filename=source_filename)
        return profile

    except DocumentProcessingError as e:
        logger.warning(
            "job_description_analyze_failed",
            error_code=e.error_code,
            detail=e.detail,
        )
        raise _handle_processing_error(e)

    except Exception as e:
        logger.error(
            "job_description_analyze_error",
            error=str(e),
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                error="Internal server error during analysis",
                error_code="INTERNAL_ERROR",
                detail=str(e),
            ).model_dump(),
        )