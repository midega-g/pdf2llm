"""Tests for custom exceptions and data models."""

import pytest

from pdf2llm import (
    BookmarkError,
    Chunk,
    ChunkSizeError,
    ExtractionResult,
    InvalidPDFError,
    PDFMetadata,
    PDF2LLMError,
    PageRangeError,
)
from pdf2llm.exceptions import (
    BookmarkError as BookmarkErrorDirect,
    ChunkSizeError as ChunkSizeErrorDirect,
    InvalidPDFError as InvalidPDFErrorDirect,
    PageRangeError as PageRangeErrorDirect,
    PDF2LLMError as PDF2LLMErrorDirect,
)
from pdf2llm.models import (
    Chunk as ChunkDirect,
    ExtractionResult as ExtractionResultDirect,
    PDFMetadata as PDFMetadataDirect,
)


class TestExceptionHierarchy:
    """Test that all exceptions inherit from PDF2LLMError."""

    def test_page_range_error_inherits_from_base(self):
        assert issubclass(PageRangeError, PDF2LLMError)

    def test_invalid_pdf_error_inherits_from_base(self):
        assert issubclass(InvalidPDFError, PDF2LLMError)

    def test_chunk_size_error_inherits_from_base(self):
        assert issubclass(ChunkSizeError, PDF2LLMError)

    def test_bookmark_error_inherits_from_base(self):
        assert issubclass(BookmarkError, PDF2LLMError)

    def test_base_error_inherits_from_exception(self):
        assert issubclass(PDF2LLMError, Exception)

    def test_page_range_error_is_catchable_as_base(self):
        with pytest.raises(PDF2LLMError):
            raise PageRangeError("invalid range")

    def test_invalid_pdf_error_is_catchable_as_base(self):
        with pytest.raises(PDF2LLMError):
            raise InvalidPDFError("not a pdf")

    def test_chunk_size_error_is_catchable_as_base(self):
        with pytest.raises(PDF2LLMError):
            raise ChunkSizeError("too small")

    def test_bookmark_error_is_catchable_as_base(self):
        with pytest.raises(PDF2LLMError):
            raise BookmarkError("no bookmarks")


class TestExceptionMessages:
    """Test that exceptions preserve their messages."""

    def test_page_range_error_message(self):
        err = PageRangeError("Page 50 exceeds total pages 20")
        assert str(err) == "Page 50 exceeds total pages 20"

    def test_invalid_pdf_error_message(self):
        err = InvalidPDFError("File is not a valid PDF: test.txt")
        assert str(err) == "File is not a valid PDF: test.txt"

    def test_chunk_size_error_message(self):
        err = ChunkSizeError("Chunk size must be at least 100 tokens")
        assert str(err) == "Chunk size must be at least 100 tokens"

    def test_bookmark_error_message(self):
        err = BookmarkError("PDF has no bookmarks")
        assert str(err) == "PDF has no bookmarks"


class TestPDFMetadata:
    """Test PDFMetadata dataclass."""

    def test_create_with_title(self):
        meta = PDFMetadata(title="My Book", total_pages=100, filename="book.pdf")
        assert meta.title == "My Book"
        assert meta.total_pages == 100
        assert meta.filename == "book.pdf"

    def test_create_without_title(self):
        meta = PDFMetadata(title=None, total_pages=5, filename="report.pdf")
        assert meta.title is None
        assert meta.total_pages == 5
        assert meta.filename == "report.pdf"


class TestExtractionResult:
    """Test ExtractionResult dataclass."""

    def test_create_extraction_result(self):
        meta = PDFMetadata(title="Test", total_pages=3, filename="test.pdf")
        pages = {1: "Page one content", 2: "Page two content", 3: "Page three content"}
        result = ExtractionResult(pages=pages, metadata=meta)
        assert result.pages == pages
        assert result.metadata == meta
        assert len(result.pages) == 3

    def test_extraction_result_empty_pages(self):
        meta = PDFMetadata(title=None, total_pages=0, filename="empty.pdf")
        result = ExtractionResult(pages={}, metadata=meta)
        assert result.pages == {}


class TestChunk:
    """Test Chunk dataclass."""

    def test_create_chunk(self):
        chunk = Chunk(
            content="Some text content",
            page_numbers=[1, 2, 3],
            token_count=50,
        )
        assert chunk.content == "Some text content"
        assert chunk.page_numbers == [1, 2, 3]
        assert chunk.token_count == 50

    def test_chunk_single_page(self):
        chunk = Chunk(content="Single page", page_numbers=[5], token_count=10)
        assert chunk.page_numbers == [5]


class TestDirectImports:
    """Test that direct imports from submodules work."""

    def test_exceptions_direct_import(self):
        assert PDF2LLMErrorDirect is PDF2LLMError
        assert PageRangeErrorDirect is PageRangeError
        assert InvalidPDFErrorDirect is InvalidPDFError
        assert ChunkSizeErrorDirect is ChunkSizeError
        assert BookmarkErrorDirect is BookmarkError

    def test_models_direct_import(self):
        assert PDFMetadataDirect is PDFMetadata
        assert ExtractionResultDirect is ExtractionResult
        assert ChunkDirect is Chunk
