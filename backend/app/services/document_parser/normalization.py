"""Text normalization utilities for document processing."""

import re
import unicodedata
from typing import Optional


def normalize_text(text: str, aggressive: bool = False) -> str:
    """
    Normalize extracted text for consistent processing.

    Args:
        text: Raw extracted text
        aggressive: If True, applies more aggressive cleanup

    Returns:
        Normalized text
    """
    if not text:
        return ""

    # Unicode normalization (NFKC - compatibility decomposition + canonical composition)
    text = unicodedata.normalize("NFKC", text)

    # Replace common Unicode whitespace with ASCII equivalents
    text = _normalize_whitespace_chars(text)

    # Remove excessive whitespace
    text = _normalize_whitespace(text)

    # Remove excessive newlines
    text = _normalize_newlines(text)

    # Clean up common PDF artifacts
    text = _clean_pdf_artifacts(text)

    # Clean up common DOCX artifacts
    text = _clean_docx_artifacts(text)

    if aggressive:
        text = _aggressive_cleanup(text)

    return text.strip()


def _normalize_whitespace_chars(text: str) -> str:
    """Replace Unicode whitespace characters with ASCII equivalents."""
    replacements = {
        " ": " ",  # Non-breaking space
        " ": " ",  # En quad
        " ": " ",  # Em quad
        " ": " ",  # En space
        " ": " ",  # Em space
        " ": " ",  # Three-per-em space
        " ": " ",  # Four-per-em space
        " ": " ",  # Six-per-em space
        " ": " ",  # Figure space
        " ": " ",  # Punctuation space
        " ": " ",  # Thin space
        " ": " ",  # Hair space
        "​": "",   # Zero-width space
        "‌": "",   # Zero-width non-joiner
        "‍": "",   # Zero-width joiner
        "‎": "",   # Left-to-right mark
        "‏": "",   # Right-to-left mark
        " ": "\n", # Line separator
        " ": "\n", # Paragraph separator
        "‪": "",   # Left-to-right embedding
        "‫": "",   # Right-to-left embedding
        "‬": "",   # Pop directional formatting
        "‭": "",   # Left-to-right override
        "‮": "",   # Right-to-left override
        "﻿": "",   # Zero-width no-break space (BOM)
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text


def _normalize_whitespace(text: str) -> str:
    """Replace multiple spaces with single space."""
    # Replace multiple spaces (but not newlines) with single space
    text = re.sub(r"[^\S\n]+", " ", text)
    # Remove spaces at start/end of lines
    text = re.sub(r"^[ \t]+|[ \t]+$", "", text, flags=re.MULTILINE)
    return text


def _normalize_newlines(text: str) -> str:
    """Normalize excessive newlines while preserving line breaks and paragraph structure."""
    # Replace 3+ newlines with 2 newlines (paragraph break)
    text = re.sub(r"\r\n", "\n", text)
    text = re.sub(r"\r", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def _clean_pdf_artifacts(text: str) -> str:
    """Clean common PDF extraction artifacts."""
    # Remove common PDF header/footer patterns
    patterns = [
        r"(?i)page\s*\d+\s*(?:of\s*\d+)?",  # Page numbers
        r"(?i)confidential",  # Confidential watermarks
        r"(?i)draft",  # Draft watermarks
        r"(?i)copyright\s*(?:\d{4})?(?:\s*\(c\))?",  # Copyright notices
        r"(?i)all rights reserved",  # Rights notices
    ]

    for pattern in patterns:
        text = re.sub(pattern, "", text, flags=re.MULTILINE)

    return text


def _clean_docx_artifacts(text: str) -> str:
    """Clean common DOCX extraction artifacts."""
    # Remove common DOCX XML artifacts that might leak through
    patterns = [
        r"<[^>]+>",  # Any remaining XML tags
        r"\s*xmlns:[^>]+",  # XML namespace declarations
        r"\s*<?xml[^>]+>?",  # XML declarations
    ]

    for pattern in patterns:
        text = re.sub(pattern, "", text, flags=re.MULTILINE)

    return text


def _aggressive_cleanup(text: str) -> str:
    """Apply more aggressive text cleanup."""
    # Remove repeated punctuation (except periods)
    text = re.sub(r"([!?,;:])\1+", r"\1", text)

    # Normalize dashes
    text = re.sub(r"\s*[-—–]\s*", " - ", text)

    # Remove orphaned quotation marks
    text = re.sub(r'"(?=[^\w\s])|"', "", text)
    text = re.sub(r'"(?=[^\w\s])|"', "", text)

    # Remove special characters but keep essential punctuation
    # Keep: letters, numbers, spaces, periods, commas, hyphens, parentheses, @, #, +, /, .
    text = re.sub(r"[^\w\s.,\-()@#/+]", " ", text)

    return text


def extract_email(text: str) -> Optional[str]:
    """Extract email address from text."""
    email_pattern = r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
    match = re.search(email_pattern, text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    """Extract phone number from text."""
    phone_patterns = [
        r"(?:\+?\d{1,3}[\s\-]?)?\(?\d{2,4}\)?[\s\-]?\d{3,4}[\s\-]?\d{3,4}",
        r"\d{3}[\s\-]\d{3}[\s\-]\d{4}",
    ]

    for pattern in phone_patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0).strip()

    return None