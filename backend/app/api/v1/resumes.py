"""Resume extraction API endpoints."""

from fastapi import APIRouter, File, HTTPException, UploadFile, status
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.schemas.document import (
    ErrorResponse,
    ExtractionMetadata,
    ResumeExtractResponse,
)
from app.schemas.profile import ResumeProfileResponse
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
from app.services.information_extraction import extract_resume_profile

logger = get_logger(__name__)

router = APIRouter(prefix="/resumes", tags=["resumes"])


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
    response_model=ResumeExtractResponse,
    summary="Extract text from resume",
    description="Upload a resume file (PDF or DOCX) and extract text content with metadata",
    responses={
        200: {"description": "Successfully extracted text from resume"},
        400: {"description": "Bad request - unsupported file type or empty file", "model": ErrorResponse},
        413: {"description": "File too large", "model": ErrorResponse},
        422: {"description": "Unprocessable entity - corrupted or invalid file", "model": ErrorResponse},
        500: {"description": "Internal server error", "model": ErrorResponse},
    },
)
async def extract_resume(
    file: UploadFile = File(..., description="Resume file (PDF or DOCX)"),
    normalize: bool = True,
) -> ResumeExtractResponse:
    """
    Extract text from an uploaded resume file.

    Args:
        file: Uploaded resume file (PDF or DOCX)
        normalize: Whether to apply text normalization

    Returns:
        Extracted text with metadata
    """
    # Read file content
    content = await file.read()

    # Validate filename
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorResponse(
                error="No filename provided",
                error_code="NO_FILENAME",
            ).model_dump(),
        )

    logger.info(
        "resume_extract_request",
        filename=file.filename,
        content_type=file.content_type,
        file_size=len(content),
    )

    try:
        processor = get_document_processor()
        result = processor.process_resume(
            filename=file.filename,
            content=content,
            normalize=normalize,
        )

        return ResumeExtractResponse(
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
            "resume_extract_failed",
            filename=file.filename,
            error_code=e.error_code,
            detail=e.detail,
        )
        raise _handle_processing_error(e)

    except Exception as e:
        logger.error(
            "resume_extract_error",
            filename=file.filename,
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
    response_model=ResumeProfileResponse,
    summary="Analyze and extract structured profile from resume",
    description="Upload a resume (PDF/DOCX) to extract structured contact, skills, experience, education, and projects",
    responses={
        200: {"description": "Successfully analyzed resume into structured profile"},
        400: {"description": "Bad request - unsupported file type or empty file", "model": ErrorResponse},
        413: {"description": "File too large", "model": ErrorResponse},
        422: {"description": "Unprocessable entity - corrupted or invalid file", "model": ErrorResponse},
        500: {"description": "Internal server error", "model": ErrorResponse},
    },
)
async def analyze_resume(
    file: UploadFile = File(..., description="Resume file (PDF or DOCX)"),
    normalize: bool = True,
) -> ResumeProfileResponse:
    """
    Extract structured information and domain profile from an uploaded resume file.
    """
    content = await file.read()

    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorResponse(
                error="No filename provided",
                error_code="NO_FILENAME",
            ).model_dump(),
        )

    logger.info(
        "resume_analyze_request",
        filename=file.filename,
        content_type=file.content_type,
        file_size=len(content),
    )

    try:
        processor = get_document_processor()
        result = processor.process_resume(
            filename=file.filename,
            content=content,
            normalize=normalize,
        )

        profile = extract_resume_profile(text=result.text, filename=result.filename)
        return profile

    except DocumentProcessingError as e:
        logger.warning(
            "resume_analyze_failed",
            filename=file.filename,
            error_code=e.error_code,
            detail=e.detail,
        )
        raise _handle_processing_error(e)

    except Exception as e:
        logger.error(
            "resume_analyze_error",
            filename=file.filename,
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