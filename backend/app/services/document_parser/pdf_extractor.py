"""PDF text extraction using PyMuPDF."""

import fitz  # PyMuPDF
from typing import Optional

from app.services.document_parser.exceptions import (
    CorruptedFileError,
    ExtractionError,
)
from app.services.document_parser.normalization import normalize_text


def extract_text_from_pdf(
    content: bytes,
    normalize: bool = True,
) -> tuple[str, dict]:
    """
    Extract text from PDF content.

    Args:
        content: PDF file content as bytes
        normalize: Whether to normalize extracted text

    Returns:
        Tuple of (extracted_text, metadata)

    Raises:
        CorruptedFileError: If PDF is corrupted
        ExtractionError: If extraction fails
    """
    if not content:
        raise CorruptedFileError("PDF content is empty")

    try:
        doc = fitz.open(stream=content, filetype="pdf")
    except Exception as e:
        raise CorruptedFileError(
            "Failed to open PDF - may be corrupted or password-protected",
            detail=str(e),
        ) from e

    try:
        metadata = {
            "page_count": doc.page_count,
            "is_encrypted": doc.is_encrypted,
            "metadata": doc.metadata or {},
        }

        if doc.is_encrypted:
            raise CorruptedFileError(
                "PDF is encrypted and cannot be processed",
                detail="Please provide an unencrypted PDF",
            )

        if doc.page_count == 0:
            raise ExtractionError("PDF has no pages")

        text_parts = []
        for page_num in range(doc.page_count):
            page = doc[page_num]
            page_text = page.get_text("text")
            if page_text:
                text_parts.append(page_text)

        extracted_text = "\n".join(text_parts)

        if not extracted_text or not extracted_text.strip():
            # Try alternative extraction method for image-based PDFs
            extracted_text = _extract_with_ocr_fallback(doc)
            if not extracted_text or not extracted_text.strip():
                raise ExtractionError(
                    "No text could be extracted from PDF",
                    detail="The PDF may be image-based or contain no extractable text",
                )

        if normalize:
            extracted_text = normalize_text(extracted_text)

        metadata["character_count"] = len(extracted_text)
        metadata["word_count"] = len(extracted_text.split())

        return extracted_text, metadata

    finally:
        doc.close()


def _extract_with_ocr_fallback(doc: fitz.Document) -> str:
    """
    Fallback extraction for image-based PDFs using PyMuPDF's text extraction
    with different options. Note: True OCR would require tesseract.
    """
    text_parts = []
    for page_num in range(doc.page_count):
        page = doc[page_num]
        # Try different extraction modes
        page_text = page.get_text("text", flags=fitz.TEXT_PRESERVE_WHITESPACE)
        if not page_text:
            page_text = page.get_text("blocks")
            if isinstance(page_text, list):
                page_text = "\n".join([block[4] for block in page_text if block[4]])
        if page_text:
            text_parts.append(page_text)
    return "\n".join(text_parts)


def is_pdf(content: bytes) -> bool:
    """
    Check if content is a valid PDF.

    Args:
        content: File content bytes

    Returns:
        True if content appears to be a PDF
    """
    return content[:4] == b"%PDF"