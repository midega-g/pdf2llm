"""Metadata header and page delimiter formatting."""

from datetime import datetime, timezone

from pdf2llm.models import ExtractionResult

SEPARATOR = "=" * 30


def format_metadata_header(
    filename: str,
    title: str | None,
    pages_extracted: str,
    total_pages: int,
    timestamp: str,
) -> str:
    """Generate the metadata header block.

    The header is bounded by lines of 30 equal signs above and below,
    and contains source filename, optional title, pages extracted,
    total pages, and an ISO 8601 timestamp.
    """
    lines = [SEPARATOR]
    lines.append(f"Source: {filename}")
    if title:
        lines.append(f"Title: {title}")
    lines.append(f"Pages extracted: {pages_extracted}")
    lines.append(f"Total pages: {total_pages}")
    lines.append(f"Timestamp: {timestamp}")
    lines.append(SEPARATOR)
    return "\n".join(lines)


def format_page_delimiter(page_number: int) -> str:
    """Generate a page delimiter line.

    Format: line of 30 '=' signs, then 'PAGE N', then line of 30 '=' signs.
    """
    return f"{SEPARATOR}\nPAGE {page_number}\n{SEPARATOR}"


def format_document(
    result: ExtractionResult,
    pages_extracted_str: str,
) -> str:
    """Assemble the full output document with header and delimiters.

    Generates a timestamp, builds the metadata header, then appends
    each page with its delimiter.
    """
    timestamp = datetime.now(timezone.utc).isoformat()

    header = format_metadata_header(
        filename=result.metadata.filename,
        title=result.metadata.title,
        pages_extracted=pages_extracted_str,
        total_pages=result.metadata.total_pages,
        timestamp=timestamp,
    )

    sections = [header]
    for page_number in sorted(result.pages.keys()):
        delimiter = format_page_delimiter(page_number)
        page_content = result.pages[page_number]
        sections.append(f"{delimiter}\n{page_content}")

    return "\n\n".join(sections)
