"""Page range parsing and validation."""

import re

from pdf2llm.exceptions import PageRangeError


def parse_page_range(range_str: str, total_pages: int) -> list[int]:
    """
    Parse a page range string into a sorted, deduplicated list of page numbers.

    Args:
        range_str: String like "1-10,25,30-40"
        total_pages: Total pages in the PDF (for validation)

    Returns:
        Sorted list of unique page numbers (1-indexed)

    Raises:
        PageRangeError: If range is invalid or out of bounds
    """
    if not range_str or not range_str.strip():
        raise PageRangeError("Page range string cannot be empty")

    pages: set[int] = set()
    parts = range_str.split(",")

    for part in parts:
        part = part.strip()
        if not part:
            raise PageRangeError(f"Invalid page range syntax: '{range_str}'")

        if "-" in part:
            # Handle range like "1-10"
            match = re.fullmatch(r"(\d+)\s*-\s*(\d+)", part)
            if not match:
                raise PageRangeError(
                    f"Invalid page range syntax: '{part}'"
                )
            start = int(match.group(1))
            end = int(match.group(2))

            if start <= 0 or end <= 0:
                raise PageRangeError(
                    f"Page numbers must be greater than 0, got: '{part}'"
                )
            if start > end:
                raise PageRangeError(
                    f"Invalid range: start ({start}) is greater than end ({end})"
                )
            if end > total_pages:
                raise PageRangeError(
                    f"Page {end} is out of range (PDF has {total_pages} pages)"
                )

            pages.update(range(start, end + 1))
        else:
            # Handle single page like "25"
            if not re.fullmatch(r"\d+", part):
                raise PageRangeError(
                    f"Invalid page number: '{part}'"
                )
            page = int(part)

            if page <= 0:
                raise PageRangeError(
                    f"Page numbers must be greater than 0, got: {page}"
                )
            if page > total_pages:
                raise PageRangeError(
                    f"Page {page} is out of range (PDF has {total_pages} pages)"
                )

            pages.add(page)

    return sorted(pages)


def format_page_range(pages: list[int]) -> str:
    """
    Format a list of page numbers back into a compact range string.

    Args:
        pages: Sorted list of page numbers

    Returns:
        Compact string like "1-10, 25, 30-40"
    """
    if not pages:
        return ""

    sorted_pages = sorted(set(pages))
    ranges: list[str] = []
    start = sorted_pages[0]
    end = sorted_pages[0]

    for page in sorted_pages[1:]:
        if page == end + 1:
            end = page
        else:
            if start == end:
                ranges.append(str(start))
            else:
                ranges.append(f"{start}-{end}")
            start = page
            end = page

    # Append the last range
    if start == end:
        ranges.append(str(start))
    else:
        ranges.append(f"{start}-{end}")

    return ", ".join(ranges)
