"""Unit tests for pdf2llm formatter module."""

from unittest.mock import patch

from pdf2llm.formatter import (
    SEPARATOR,
    format_document,
    format_metadata_header,
    format_page_delimiter,
)
from pdf2llm.models import ExtractionResult, PDFMetadata


class TestFormatMetadataHeader:
    """Tests for format_metadata_header."""

    def test_header_contains_filename(self):
        header = format_metadata_header(
            filename="book",
            title=None,
            pages_extracted="1-10",
            total_pages=100,
            timestamp="2024-01-15T10:30:00+00:00",
        )
        assert "Source: book" in header

    def test_header_contains_title_when_provided(self):
        header = format_metadata_header(
            filename="book",
            title="My Great Book",
            pages_extracted="1-5",
            total_pages=50,
            timestamp="2024-01-15T10:30:00+00:00",
        )
        assert "Title: My Great Book" in header

    def test_header_omits_title_when_none(self):
        header = format_metadata_header(
            filename="book",
            title=None,
            pages_extracted="1-5",
            total_pages=50,
            timestamp="2024-01-15T10:30:00+00:00",
        )
        assert "Title:" not in header

    def test_header_contains_pages_extracted(self):
        header = format_metadata_header(
            filename="book",
            title=None,
            pages_extracted="1-10, 25",
            total_pages=100,
            timestamp="2024-01-15T10:30:00+00:00",
        )
        assert "Pages extracted: 1-10, 25" in header

    def test_header_contains_total_pages(self):
        header = format_metadata_header(
            filename="book",
            title=None,
            pages_extracted="1-5",
            total_pages=200,
            timestamp="2024-01-15T10:30:00+00:00",
        )
        assert "Total pages: 200" in header

    def test_header_contains_timestamp(self):
        header = format_metadata_header(
            filename="book",
            title=None,
            pages_extracted="1-5",
            total_pages=50,
            timestamp="2024-01-15T10:30:00+00:00",
        )
        assert "Timestamp: 2024-01-15T10:30:00+00:00" in header

    def test_header_bounded_by_30_equal_signs(self):
        header = format_metadata_header(
            filename="book",
            title=None,
            pages_extracted="1-5",
            total_pages=50,
            timestamp="2024-01-15T10:30:00+00:00",
        )
        lines = header.split("\n")
        assert lines[0] == "=" * 30
        assert lines[-1] == "=" * 30

    def test_header_with_title_structure(self):
        header = format_metadata_header(
            filename="report",
            title="Annual Report 2024",
            pages_extracted="1-50",
            total_pages=50,
            timestamp="2024-06-01T12:00:00+00:00",
        )
        lines = header.split("\n")
        assert lines[0] == SEPARATOR
        assert lines[1] == "Source: report"
        assert lines[2] == "Title: Annual Report 2024"
        assert lines[3] == "Pages extracted: 1-50"
        assert lines[4] == "Total pages: 50"
        assert lines[5] == "Timestamp: 2024-06-01T12:00:00+00:00"
        assert lines[6] == SEPARATOR


class TestFormatPageDelimiter:
    """Tests for format_page_delimiter."""

    def test_delimiter_contains_page_number(self):
        delimiter = format_page_delimiter(1)
        assert "PAGE 1" in delimiter

    def test_delimiter_bounded_by_30_equal_signs(self):
        delimiter = format_page_delimiter(5)
        lines = delimiter.split("\n")
        assert len(lines) == 3
        assert lines[0] == "=" * 30
        assert lines[1] == "PAGE 5"
        assert lines[2] == "=" * 30

    def test_delimiter_with_large_page_number(self):
        delimiter = format_page_delimiter(999)
        assert "PAGE 999" in delimiter
        lines = delimiter.split("\n")
        assert lines[0] == SEPARATOR
        assert lines[2] == SEPARATOR


class TestFormatDocument:
    """Tests for format_document."""

    def test_document_contains_metadata_header(self):
        result = ExtractionResult(
            pages={1: "Hello world"},
            metadata=PDFMetadata(title=None, total_pages=1, filename="test"),
        )
        doc = format_document(result, "1")
        assert "Source: test" in doc
        assert "Total pages: 1" in doc

    def test_document_contains_page_delimiters(self):
        result = ExtractionResult(
            pages={1: "Page one content", 2: "Page two content"},
            metadata=PDFMetadata(title=None, total_pages=2, filename="test"),
        )
        doc = format_document(result, "1-2")
        assert "PAGE 1" in doc
        assert "PAGE 2" in doc

    def test_document_contains_page_content(self):
        result = ExtractionResult(
            pages={1: "First page text", 3: "Third page text"},
            metadata=PDFMetadata(title="Doc", total_pages=5, filename="test"),
        )
        doc = format_document(result, "1, 3")
        assert "First page text" in doc
        assert "Third page text" in doc

    def test_document_pages_in_sorted_order(self):
        result = ExtractionResult(
            pages={3: "Three", 1: "One", 2: "Two"},
            metadata=PDFMetadata(title=None, total_pages=3, filename="test"),
        )
        doc = format_document(result, "1-3")
        pos_one = doc.index("PAGE 1")
        pos_two = doc.index("PAGE 2")
        pos_three = doc.index("PAGE 3")
        assert pos_one < pos_two < pos_three

    def test_document_generates_iso_timestamp(self):
        result = ExtractionResult(
            pages={1: "Content"},
            metadata=PDFMetadata(title=None, total_pages=1, filename="test"),
        )
        with patch("pdf2llm.formatter.datetime") as mock_dt:
            mock_dt.now.return_value.isoformat.return_value = "2024-01-15T10:30:00+00:00"
            mock_dt.now.return_value = mock_dt.now.return_value
            from datetime import timezone

            doc = format_document(result, "1")
            mock_dt.now.assert_called_once_with(timezone.utc)
        assert "Timestamp:" in doc

    def test_document_includes_title_when_available(self):
        result = ExtractionResult(
            pages={1: "Content"},
            metadata=PDFMetadata(title="My Title", total_pages=10, filename="doc"),
        )
        doc = format_document(result, "1")
        assert "Title: My Title" in doc
