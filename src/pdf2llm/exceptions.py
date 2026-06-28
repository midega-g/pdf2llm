"""Custom exception classes for pdf2llm."""


class PDF2LLMError(Exception):
    """Base exception for pdf2llm."""

    pass


class PageRangeError(PDF2LLMError):
    """Invalid page range specification."""

    pass


class InvalidPDFError(PDF2LLMError):
    """File is not a valid PDF."""

    pass


class ChunkSizeError(PDF2LLMError):
    """Chunk size is too small."""

    pass


class BookmarkError(PDF2LLMError):
    """Bookmark not found or PDF has no bookmarks."""

    pass
