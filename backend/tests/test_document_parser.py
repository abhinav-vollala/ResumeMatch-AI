"""Tests for document parser service."""

import pytest
from io import BytesIO

from docx import Document

from app.services.document_parser.docx_extractor import (
    extract_text_from_docx,
    is_docx,
)
from app.services.document_parser.exceptions import (
    CorruptedFileError,
    EmptyFileError,
    ExtractionError,
    FileTooLargeError,
    InvalidFileContentError,
    UnsupportedFileTypeError,
)
from app.services.document_parser.normalization import (
    normalize_text,
    extract_email,
    extract_phone,
)
from app.services.document_parser.pdf_extractor import (
    extract_text_from_pdf,
    is_pdf,
)
from app.services.document_parser.processor import DocumentProcessor, get_document_processor
from app.services.document_parser.validation import (
    validate_file_size,
    validate_file_type,
)


class TestFileValidation:
    """Tests for file validation."""

    def test_validate_file_type_pdf_valid(self):
        """Test valid PDF file validation."""
        content = b"%PDF-1.4\n%test content"
        result = validate_file_type("resume.pdf", content)
        assert result == "pdf"

    def test_validate_file_type_docx_valid(self):
        """Test valid DOCX file validation."""
        content = b"PK\x03\x04\x14\x00"
        result = validate_file_type("resume.docx", content)
        assert result == "docx"

    def test_validate_file_type_unsupported_extension(self):
        """Test unsupported file extension."""
        content = b"some content"
        with pytest.raises(UnsupportedFileTypeError) as exc:
            validate_file_type("resume.txt", content)
        assert "Unsupported file type" in str(exc.value)

    def test_validate_file_type_empty_file(self):
        """Test empty file detection."""
        content = b""
        with pytest.raises(EmptyFileError):
            validate_file_type("resume.pdf", content)

    def test_validate_file_size_within_limit(self):
        """Test file size within limit."""
        content = b"x" * (1024 * 1024)  # 1MB
        validate_file_size(content, max_size_mb=10)

    def test_validate_file_size_exceeds_limit(self):
        """Test file size exceeding limit."""
        content = b"x" * (11 * 1024 * 1024)  # 11MB
        with pytest.raises(FileTooLargeError):
            validate_file_size(content, max_size_mb=10)


class TestTextNormalization:
    """Tests for text normalization."""

    def test_normalize_text_basic(self):
        """Test basic text normalization."""
        text = "  Hello   World  \n\n\n  Test  "
        result = normalize_text(text)
        assert result == "Hello World\n\nTest"

    def test_normalize_text_unicode_spaces(self):
        """Test Unicode space normalization."""
        text = "Hello World"  # Non-breaking space
        result = normalize_text(text)
        assert "Hello World" == result

    def test_normalize_text_excessive_newlines(self):
        """Test excessive newline normalization."""
        text = "Line 1\n\n\n\nLine 2"
        result = normalize_text(text)
        assert result == "Line 1\n\nLine 2"

    def test_normalize_text_pdf_artifacts(self):
        """Test PDF artifact cleaning."""
        text = "Content\nPage 1 of 10\nMore content"
        result = normalize_text(text)
        assert "Page 1 of 10" not in result

    def test_normalize_text_empty(self):
        """Test empty text handling."""
        result = normalize_text("")
        assert result == ""

        result = normalize_text("   \n\n  ")
        assert result == ""

    def test_extract_email(self):
        """Test email extraction."""
        text = "Contact me at john.doe@example.com for more info"
        result = extract_email(text)
        assert result == "john.doe@example.com"

    def test_extract_email_none(self):
        """Test email extraction when none exists."""
        text = "No email here"
        result = extract_email(text)
        assert result is None

    def test_extract_phone(self):
        """Test phone extraction."""
        text = "Call me at (555) 123-4567"
        result = extract_phone(text)
        assert result is not None
        assert "555" in result

    def test_extract_phone_formats(self):
        """Test various phone formats."""
        texts = [
            "555-123-4567",
            "(555) 123-4567",
            "+1 555 123 4567",
        ]
        for text in texts:
            result = extract_phone(text)
            assert result is not None, f"Failed for: {text}"


class TestPDFExtractor:
    """Tests for PDF extraction."""

    def test_is_pdf_valid(self):
        """Test PDF detection."""
        content = b"%PDF-1.4\ncontent"
        assert is_pdf(content) is True

    def test_is_pdf_invalid(self):
        """Test non-PDF detection."""
        content = b"not a pdf"
        assert is_pdf(content) is False

    def test_extract_text_from_pdf_simple(self):
        """Test extraction from simple PDF."""
        # Create a simple PDF using PyMuPDF
        import fitz
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((50, 50), "Test Resume\nJohn Doe\nSoftware Engineer")
        pdf_bytes = doc.tobytes()
        doc.close()

        text, metadata = extract_text_from_pdf(pdf_bytes)
        assert "Test Resume" in text
        assert "John Doe" in text
        assert "Software Engineer" in text
        assert metadata["page_count"] == 1
        assert metadata["character_count"] > 0

    def test_extract_text_from_pdf_empty(self):
        """Test extraction from empty PDF."""
        import fitz
        doc = fitz.open()
        doc.new_page()  # Empty page
        pdf_bytes = doc.tobytes()
        doc.close()

        with pytest.raises(ExtractionError):
            extract_text_from_pdf(pdf_bytes)


class TestDOCXExtractor:
    """Tests for DOCX extraction."""

    def test_is_docx_valid(self):
        """Test DOCX detection."""
        content = b"PK\x03\x04\x14\x00"
        assert is_docx(content) is True

    def test_is_docx_invalid(self):
        """Test non-DOCX detection."""
        content = b"not a docx"
        assert is_docx(content) is False

    def test_extract_text_from_docx_simple(self):
        """Test extraction from simple DOCX."""
        doc = Document()
        doc.add_paragraph("Test Resume")
        doc.add_paragraph("John Doe")
        doc.add_paragraph("Software Engineer")

        doc_bytes = BytesIO()
        doc.save(doc_bytes)
        content = doc_bytes.getvalue()

        text, metadata = extract_text_from_docx(content)
        assert "Test Resume" in text
        assert "John Doe" in text
        assert "Software Engineer" in text
        assert metadata["paragraph_count"] == 3

    def test_extract_text_from_docx_with_table(self):
        """Test extraction from DOCX with table."""
        doc = Document()
        doc.add_paragraph("Skills")
        table = doc.add_table(rows=2, cols=2)
        table.rows[0].cells[0].text = "Python"
        table.rows[0].cells[1].text = "Advanced"
        table.rows[1].cells[0].text = "SQL"
        table.rows[1].cells[1].text = "Intermediate"

        doc_bytes = BytesIO()
        doc.save(doc_bytes)
        content = doc_bytes.getvalue()

        text, metadata = extract_text_from_docx(content)
        assert "Python" in text
        assert "SQL" in text
        assert metadata["table_count"] == 1


class TestDocumentProcessor:
    """Tests for main document processor."""

    def test_processor_resume_pdf(self):
        """Test resume PDF processing."""
        import fitz
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((50, 50), "Resume Content\nSkills: Python, SQL")
        pdf_bytes = doc.tobytes()
        doc.close()

        processor = DocumentProcessor()
        result = processor.process_resume("test.pdf", pdf_bytes)

        assert result.filename == "test.pdf"
        assert result.file_type == "pdf"
        assert result.page_count == 1
        assert "Resume Content" in result.text
        assert "Python" in result.text

    def test_processor_resume_docx(self):
        """Test resume DOCX processing."""
        doc = Document()
        doc.add_paragraph("Resume Content")
        doc.add_paragraph("Skills: Python, SQL")

        doc_bytes = BytesIO()
        doc.save(doc_bytes)
        content = doc_bytes.getvalue()

        processor = DocumentProcessor()
        result = processor.process_resume("test.docx", content)

        assert result.filename == "test.docx"
        assert result.file_type == "docx"
        assert result.paragraph_count == 2
        assert "Resume Content" in result.text

    def test_processor_job_description_text(self):
        """Test job description text processing."""
        processor = DocumentProcessor()
        text = "We are looking for a Python developer with SQL experience."
        result = processor.process_text(text)

        assert result.file_type == "text"
        assert "Python" in result.text
        assert "developer" in result.text

    def test_processor_empty_text(self):
        """Test empty text processing."""
        processor = DocumentProcessor()
        with pytest.raises(EmptyFileError):
            processor.process_text("")

    def test_processor_file_too_large(self):
        """Test file too large rejection."""
        processor = DocumentProcessor(max_file_size_mb=1)
        content = b"x" * (2 * 1024 * 1024)  # 2MB
        with pytest.raises(FileTooLargeError):
            processor.process_resume("large.pdf", content)

    def test_processor_unsupported_type(self):
        """Test unsupported file type rejection."""
        processor = DocumentProcessor()
        with pytest.raises(UnsupportedFileTypeError):
            processor.process_resume("test.txt", b"content")

    def test_processor_corrupted_pdf(self):
        """Test corrupted PDF handling."""
        processor = DocumentProcessor()
        with pytest.raises(InvalidFileContentError):
            processor.process_resume("bad.pdf", b"not a pdf")

    def test_processor_corrupted_docx(self):
        """Test corrupted DOCX handling."""
        processor = DocumentProcessor()
        with pytest.raises(InvalidFileContentError):
            processor.process_resume("bad.docx", b"not a docx")


class TestProcessorSingleton:
    """Tests for processor singleton."""

    def test_get_document_processor(self):
        """Test singleton getter."""
        p1 = get_document_processor()
        p2 = get_document_processor()
        assert p1 is p2
        assert isinstance(p1, DocumentProcessor)