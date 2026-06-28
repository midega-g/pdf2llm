"""pdf2llm - Extract PDF content into LLM-ready text files."""

__version__ = "0.1.0"

from pdf2llm.exceptions import (
    BookmarkError,
    ChunkSizeError,
    InvalidPDFError,
    PageRangeError,
    PDF2LLMError,
)
from pdf2llm.models import Chunk, ExtractionResult, PDFMetadata

__all__ = [
    "BookmarkError",
    "Chunk",
    "ChunkSizeError",
    "ExtractionResult",
    "InvalidPDFError",
    "PDFMetadata",
    "PDF2LLMError",
    "PageRangeError",
]
