"""DOCX text extraction using python-docx."""

from typing import Optional

from docx import Document
from docx.opc.exceptions import PackageNotFoundError

from app.services.document_parser.exceptions import (
    CorruptedFileError,
    ExtractionError,
)
from app.services.document_parser.normalization import normalize_text


def extract_text_from_docx(
    content: bytes,
    normalize: bool = True,
) -> tuple[str, dict]:
    """
    Extract text from DOCX content.

    Args:
        content: DOCX file content as bytes
        normalize: Whether to normalize extracted text

    Returns:
        Tuple of (extracted_text, metadata)

    Raises:
        CorruptedFileError: If DOCX is corrupted
        ExtractionError: If extraction fails
    """
    if not content:
        raise CorruptedFileError("DOCX content is empty")

    try:
        # python-docx expects a file-like object or path
        import io
        doc = Document(io.BytesIO(content))
    except PackageNotFoundError as e:
        raise CorruptedFileError(
            "Failed to open DOCX - file may be corrupted or not a valid DOCX",
            detail=str(e),
        ) from e
    except Exception as e:
        raise CorruptedFileError(
            "Failed to parse DOCX file",
            detail=str(e),
        ) from e

    try:
        metadata = {
            "paragraph_count": len(doc.paragraphs),
            "table_count": len(doc.tables),
            "core_properties": _extract_core_properties(doc),
        }

        text_parts = []

        # Extract text from paragraphs
        for para in doc.paragraphs:
            if para.text and para.text.strip():
                text_parts.append(para.text)

        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text and cell.text.strip():
                        text_parts.append(cell.text)

        extracted_text = "\n".join(text_parts)

        if not extracted_text or not extracted_text.strip():
            raise ExtractionError(
                "No text could be extracted from DOCX",
                detail="The document may be empty or contain only images",
            )

        if normalize:
            extracted_text = normalize_text(extracted_text)

        metadata["character_count"] = len(extracted_text)
        metadata["word_count"] = len(extracted_text.split())

        return extracted_text, metadata

    except (ExtractionError, CorruptedFileError):
        raise
    except Exception as e:
        raise ExtractionError(
            "Unexpected error during DOCX extraction",
            detail=str(e),
        ) from e


def _extract_core_properties(doc: Document) -> dict:
    """Extract core document properties."""
    props = doc.core_properties
    return {
        "title": props.title or "",
        "author": props.author or "",
        "created": props.created.isoformat() if props.created else None,
        "modified": props.modified.isoformat() if props.modified else None,
        "subject": props.subject or "",
        "keywords": props.keywords or "",
    }


def is_docx(content: bytes) -> bool:
    """
    Check if content is a valid DOCX.

    Args:
        content: File content bytes

    Returns:
        True if content appears to be a DOCX
    """
    # DOCX files are ZIP archives with specific structure
    return content[:4] == b"PK\x03\x04"