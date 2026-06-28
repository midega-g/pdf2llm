"""Token-based text splitting."""

import tiktoken

from pdf2llm.exceptions import ChunkSizeError
from pdf2llm.formatter import format_page_delimiter
from pdf2llm.models import Chunk

_encoding = tiktoken.get_encoding("cl100k_base")


def estimate_tokens(text: str) -> int:
    """Estimate token count for a text string using tiktoken."""
    return len(_encoding.encode(text))


def chunk_by_tokens(
    pages: dict[int, str],
    max_tokens: int,
    metadata_header: str,
) -> list[Chunk]:
    """
    Split pages into chunks that fit within token limits.

    Splits only at page boundaries. Each chunk includes the metadata header.

    Args:
        pages: page_number -> text mapping
        max_tokens: Maximum tokens per chunk (minimum 100)
        metadata_header: Header to prepend to each chunk

    Returns:
        List of Chunk objects

    Raises:
        ChunkSizeError: If max_tokens < 100
    """
    if max_tokens < 100:
        raise ChunkSizeError("Chunk size must be at least 100 tokens")

    header_tokens = estimate_tokens(metadata_header)

    chunks: list[Chunk] = []
    current_pages: list[int] = []
    current_sections: list[str] = []
    current_tokens = header_tokens

    for page_number in sorted(pages.keys()):
        delimiter = format_page_delimiter(page_number)
        page_content = pages[page_number]
        page_section = f"{delimiter}\n{page_content}"
        page_tokens = estimate_tokens(page_section)

        # If adding this page would exceed the limit and we already have pages,
        # finalize the current chunk and start a new one.
        if current_pages and (current_tokens + page_tokens) > max_tokens:
            content = _build_chunk_content(metadata_header, current_sections)
            token_count = estimate_tokens(content)
            chunks.append(Chunk(
                content=content,
                page_numbers=list(current_pages),
                token_count=token_count,
            ))
            current_pages = []
            current_sections = []
            current_tokens = header_tokens

        current_pages.append(page_number)
        current_sections.append(page_section)
        current_tokens += page_tokens

    # Finalize the last chunk if there are remaining pages
    if current_pages:
        content = _build_chunk_content(metadata_header, current_sections)
        token_count = estimate_tokens(content)
        chunks.append(Chunk(
            content=content,
            page_numbers=list(current_pages),
            token_count=token_count,
        ))

    return chunks


def _build_chunk_content(metadata_header: str, sections: list[str]) -> str:
    """Assemble chunk content from metadata header and page sections."""
    return "\n\n".join([metadata_header] + sections)
