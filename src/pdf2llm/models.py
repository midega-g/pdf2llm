"""Data models for pdf2llm."""

from dataclasses import dataclass


@dataclass
class PDFMetadata:
    """Metadata extracted from a PDF document."""

    title: str | None
    total_pages: int
    filename: str


@dataclass
class ExtractionResult:
    """Result of extracting text from a PDF."""

    pages: dict[int, str]  # page_number (1-indexed) -> extracted text
    metadata: PDFMetadata


@dataclass
class Chunk:
    """A chunk of extracted text split by token count."""

    content: str
    page_numbers: list[int]
    token_count: int
