"""Main document processor orchestrating extraction and validation."""

import os
from dataclasses import dataclass
from typing import Optional

from app.core.config import settings
from app.core.logging import get_logger
from app.services.document_parser.docx_extractor import (
    extract_text_from_docx,
    is_docx,
)
from app.services.document_parser.exceptions import (
    CorruptedFileError,
    DocumentProcessingError,
    EmptyFileError,
    ExtractionError,
    FileTooLargeError,
    InvalidFileContentError,
    UnsupportedFileTypeError,
)
from app.services.document_parser.normalization import normalize_text
from app.services.document_parser.pdf_extractor import (
    extract_text_from_pdf,
    is_pdf,
)
from app.services.document_parser.validation import (
    validate_file_size,
    validate_file_type,
)

logger = get_logger(__name__)


@dataclass
class ExtractionResult:
    """Result of document text extraction."""

    filename: str
    file_type: str
    page_count: int = 0
    paragraph_count: int = 0
    character_count: int = 0
    word_count: int = 0
    text: str = ""
    raw_metadata: dict = None


class DocumentProcessor:
    """Process documents for text extraction."""

    def __init__(
        self,
        max_file_size_mb: Optional[int] = None,
        allowed_types: Optional[list] = None,
    ):
        self.max_file_size_mb = max_file_size_mb or settings.MAX_FILE_SIZE_MB
        self.allowed_types = allowed_types or settings.ALLOWED_FILE_TYPES

    def process_resume(
        self,
        filename: str,
        content: bytes,
        normalize: bool = True,
    ) -> ExtractionResult:
        """
        Process a resume file.

        Args:
            filename: Original filename
            content: File content bytes
            normalize: Whether to normalize text

        Returns:
            ExtractionResult with extracted text and metadata
        """
        return self._process_document(filename, content, normalize, is_resume=True)

    def process_job_description(
        self,
        filename: str,
        content: bytes,
        normalize: bool = True,
    ) -> ExtractionResult:
        """
        Process a job description file.

        Args:
            filename: Original filename
            content: File content bytes
            normalize: Whether to normalize text

        Returns:
            ExtractionResult with extracted text and metadata
        """
        return self._process_document(filename, content, normalize, is_resume=False)

    def process_text(
        self,
        text: str,
        normalize: bool = True,
    ) -> ExtractionResult:
        """
        Process raw text input (e.g., pasted job description).

        Args:
            text: Raw text content
            normalize: Whether to normalize text

        Returns:
            ExtractionResult with processed text
        """
        if not text or not text.strip():
            raise EmptyFileError("Provided text is empty")

        normalized_text = normalize_text(text) if normalize else text

        return ExtractionResult(
            filename="text_input",
            file_type="text",
            character_count=len(normalized_text),
            word_count=len(normalized_text.split()),
            text=normalized_text,
            raw_metadata={"source": "text_input"},
        )

    def _process_document(
        self,
        filename: str,
        content: bytes,
        normalize: bool,
        is_resume: bool,
    ) -> ExtractionResult:
        """Internal method to process document files."""
        document_type = "resume" if is_resume else "job_description"

        logger.info(
            "document_processing_start",
            document_type=document_type,
            filename=filename,
            file_size=len(content),
        )

        # Validate file
        validate_file_size(content, self.max_file_size_mb)
        detected_type = validate_file_type(filename, content, self.allowed_types)

        # Additional content validation
        if detected_type == "pdf" and not is_pdf(content):
            raise InvalidFileContentError(
                "File extension is .pdf but content is not a valid PDF",
            )
        if detected_type == "docx" and not is_docx(content):
            raise InvalidFileContentError(
                "File extension is .docx but content is not a valid DOCX",
            )

        # Extract text based on type
        try:
            if detected_type == "pdf":
                text, metadata = extract_text_from_pdf(content, normalize=normalize)
                page_count = metadata.get("page_count", 0)
                paragraph_count = 0
            elif detected_type == "docx":
                text, metadata = extract_text_from_docx(content, normalize=normalize)
                page_count = 0
                paragraph_count = metadata.get("paragraph_count", 0)
            else:
                raise UnsupportedFileTypeError(
                    f"Unsupported file type: {detected_type}",
                    allowed_types=self.allowed_types,
                )

            result = ExtractionResult(
                filename=filename,
                file_type=detected_type,
                page_count=page_count,
                paragraph_count=paragraph_count,
                character_count=metadata.get("character_count", len(text)),
                word_count=metadata.get("word_count", len(text.split())),
                text=text,
                raw_metadata=metadata,
            )

            logger.info(
                "document_processing_success",
                document_type=document_type,
                filename=filename,
                file_type=detected_type,
                character_count=result.character_count,
            )

            return result

        except DocumentProcessingError:
            raise
        except Exception as e:
            logger.error(
                "document_processing_failed",
                document_type=document_type,
                filename=filename,
                error=str(e),
                exc_info=True,
            )
            raise ExtractionError(
                f"Failed to process {document_type}",
                detail=str(e),
            ) from e


# Singleton instance
_document_processor: Optional[DocumentProcessor] = None


def get_document_processor() -> DocumentProcessor:
    """Get or create the global document processor instance."""
    global _document_processor
    if _document_processor is None:
        _document_processor = DocumentProcessor()
    return _document_processor