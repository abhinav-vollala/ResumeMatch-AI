"""Document processing exceptions."""

from typing import Optional


class DocumentProcessingError(Exception):
    """Base exception for document processing errors."""

    def __init__(
        self,
        message: str,
        detail: Optional[str] = None,
        error_code: str = "DOCUMENT_PROCESSING_ERROR",
    ):
        self.message = message
        self.detail = detail
        self.error_code = error_code
        super().__init__(message)


class UnsupportedFileTypeError(DocumentProcessingError):
    """Raised when file type is not supported."""

    def __init__(
        self,
        message: str = "Unsupported file type",
        detail: Optional[str] = None,
        allowed_types: Optional[list] = None,
    ):
        self.allowed_types = allowed_types or []
        super().__init__(message, detail, "UNSUPPORTED_FILE_TYPE")


class FileTooLargeError(DocumentProcessingError):
    """Raised when file exceeds size limit."""

    def __init__(
        self,
        message: str = "File size exceeds limit",
        detail: Optional[str] = None,
        max_size_mb: Optional[int] = None,
    ):
        self.max_size_mb = max_size_mb
        super().__init__(message, detail, "FILE_TOO_LARGE")


class EmptyFileError(DocumentProcessingError):
    """Raised when uploaded file is empty."""

    def __init__(
        self,
        message: str = "Uploaded file is empty",
        detail: Optional[str] = None,
    ):
        super().__init__(message, detail, "EMPTY_FILE")


class CorruptedFileError(DocumentProcessingError):
    """Raised when file is corrupted or cannot be parsed."""

    def __init__(
        self,
        message: str = "File is corrupted or cannot be parsed",
        detail: Optional[str] = None,
    ):
        super().__init__(message, detail, "CORRUPTED_FILE")


class ExtractionError(DocumentProcessingError):
    """Raised when text extraction fails."""

    def __init__(
        self,
        message: str = "Failed to extract text from document",
        detail: Optional[str] = None,
    ):
        super().__init__(message, detail, "EXTRACTION_ERROR")


class InvalidFileContentError(DocumentProcessingError):
    """Raised when file content doesn't match expected type."""

    def __init__(
        self,
        message: str = "File content is invalid",
        detail: Optional[str] = None,
    ):
        super().__init__(message, detail, "INVALID_FILE_CONTENT")