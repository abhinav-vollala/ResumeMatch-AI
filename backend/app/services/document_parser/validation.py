"""File validation utilities for document processing."""

import os
from typing import List, Optional

from app.core.config import settings
from app.services.document_parser.exceptions import (
    EmptyFileError,
    FileTooLargeError,
    UnsupportedFileTypeError,
)

# Magic bytes for file type detection
MAGIC_BYTES = {
    "pdf": b"%PDF",
    "docx": b"PK\x03\x04",  # ZIP header (DOCX is a ZIP file)
}


def validate_file_type(
    filename: str,
    content: bytes,
    allowed_types: Optional[List[str]] = None,
) -> str:
    """
    Validate file type by extension and content magic bytes.

    Args:
        filename: Name of the uploaded file
        content: File content bytes
        allowed_types: List of allowed file extensions (without dots)

    Returns:
        Detected file type (lowercase)

    Raises:
        UnsupportedFileTypeError: If file type is not supported
        EmptyFileError: If file content is empty
    """
    if not content or len(content) == 0:
        raise EmptyFileError("File content is empty")

    if allowed_types is None:
        allowed_types = settings.ALLOWED_FILE_TYPES

    # Get file extension
    _, ext = os.path.splitext(filename)
    ext = ext.lower().lstrip(".")

    if ext not in allowed_types:
        raise UnsupportedFileTypeError(
            message=f"Unsupported file type: .{ext}",
            detail=f"Allowed types: {', '.join(allowed_types)}",
            allowed_types=allowed_types,
        )

    # Validate content matches extension
    detected_type = _detect_file_type(content)

    if detected_type is None:
        # For DOCX, we accept even if we can't detect the ZIP header
        # because some valid DOCX files might have different headers
        detected_type = ext
    elif detected_type != ext:
        # Allow if content is valid for the detected type
        if detected_type in allowed_types:
            detected_type = detected_type
        else:
            raise UnsupportedFileTypeError(
                message=f"File content does not match extension .{ext}",
                detail=f"File appears to be a {detected_type} file",
            )

    return detected_type


def validate_file_size(
    content: bytes,
    max_size_mb: Optional[int] = None,
) -> None:
    """
    Validate file size.

    Args:
        content: File content bytes
        max_size_mb: Maximum file size in MB (uses config default if None)

    Raises:
        FileTooLargeError: If file exceeds size limit
    """
    if max_size_mb is None:
        max_size_mb = settings.MAX_FILE_SIZE_MB

    max_size_bytes = max_size_mb * 1024 * 1024

    if len(content) > max_size_bytes:
        raise FileTooLargeError(
            message=f"File size exceeds {max_size_mb}MB limit",
            detail=f"File size: {len(content) / (1024 * 1024):.2f}MB",
            max_size_mb=max_size_mb,
        )


def _detect_file_type(content: bytes) -> Optional[str]:
    """
    Detect file type from content magic bytes.

    Args:
        content: File content bytes

    Returns:
        Detected file type or None if cannot be determined
    """
    for file_type, magic in MAGIC_BYTES.items():
        if content[: len(magic)] == magic:
            return file_type

    return None


def get_file_extension(filename: str) -> str:
    """
    Get file extension from filename.

    Args:
        filename: Name of the file

    Returns:
        Lowercase extension without dot
    """
    _, ext = os.path.splitext(filename)
    return ext.lower().lstrip(".")