"""PDF bookmark resolution."""

import re
from pathlib import Path

import fitz

from pdf2llm.exceptions import BookmarkError

# Patterns for matching TOC bookmarks
_TOC_PATTERNS = re.compile(
    r"^(table\s+of\s+contents|contents|toc)$", re.IGNORECASE
)

# Pattern for matching chapter bookmarks (e.g., "Chapter 1", "Chapter 1: Title")
_CHAPTER_PATTERN = re.compile(
    r"^chapter\s+(\d+)", re.IGNORECASE
)

# Pattern for matching appendix bookmarks
_APPENDIX_PATTERN = re.compile(
    r"^appendix", re.IGNORECASE
)


def _get_toc(pdf_path: Path) -> list[list]:
    """Get the TOC from a PDF, raising BookmarkError if empty."""
    doc = fitz.open(pdf_path)
    toc = doc.get_toc()
    doc.close()

    if not toc:
        raise BookmarkError(
            f"PDF has no bookmarks: {pdf_path.name}"
        )

    return toc


def _get_total_pages(pdf_path: Path) -> int:
    """Get total page count of the PDF."""
    doc = fitz.open(pdf_path)
    total = doc.page_count
    doc.close()
    return total


def resolve_toc(pdf_path: Path) -> list[int]:
    """Resolve Table of Contents bookmark to page numbers.

    Finds the TOC bookmark and returns pages from its start
    to the start of the first chapter (exclusive).

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        List of 1-indexed page numbers for the TOC section.

    Raises:
        BookmarkError: If the PDF has no bookmarks or no TOC bookmark is found.
    """
    toc = _get_toc(pdf_path)
    total_pages = _get_total_pages(pdf_path)

    # Find the TOC entry
    toc_page = None
    for _level, title, page in toc:
        if _TOC_PATTERNS.match(title.strip()):
            toc_page = page
            break

    if toc_page is None:
        raise BookmarkError(
            "Table of Contents bookmark not found in PDF"
        )

    # Find the first chapter or next major section after TOC
    # Look for the first bookmark that starts after the TOC page
    end_page = None
    for _level, title, page in toc:
        if page > toc_page and not _TOC_PATTERNS.match(title.strip()):
            end_page = page
            break

    if end_page is None:
        # TOC extends to end of document
        end_page = total_pages + 1

    # Return pages from TOC start to just before the next section
    return list(range(toc_page, end_page))


def resolve_chapter(pdf_path: Path, chapter_num: int) -> list[int]:
    """Resolve a chapter bookmark to page numbers.

    Finds the bookmark for chapter N and returns pages from its start
    to the start of chapter N+1 (or document end).

    Args:
        pdf_path: Path to the PDF file.
        chapter_num: The chapter number to resolve.

    Returns:
        List of 1-indexed page numbers for the chapter.

    Raises:
        BookmarkError: If the PDF has no bookmarks or the chapter is not found.
    """
    toc = _get_toc(pdf_path)
    total_pages = _get_total_pages(pdf_path)

    # Find all chapter entries and their page numbers
    chapters: dict[int, int] = {}
    for _level, title, page in toc:
        match = _CHAPTER_PATTERN.match(title.strip())
        if match:
            num = int(match.group(1))
            # Keep the first occurrence of each chapter number
            if num not in chapters:
                chapters[num] = page

    if chapter_num not in chapters:
        if not chapters:
            raise BookmarkError(
                f"No chapter bookmarks found in PDF"
            )
        available = sorted(chapters.keys())
        raise BookmarkError(
            f"Chapter {chapter_num} not found. "
            f"Available chapters: {available}"
        )

    chapter_start = chapters[chapter_num]

    # Find the start of the next chapter (or next section after this chapter)
    # Sort chapters by page number to find the next one
    sorted_chapters = sorted(chapters.items(), key=lambda x: x[1])
    chapter_end = None

    for i, (num, page) in enumerate(sorted_chapters):
        if num == chapter_num:
            # Look for the next chapter in sequence
            if i + 1 < len(sorted_chapters):
                chapter_end = sorted_chapters[i + 1][1]
            break

    if chapter_end is None:
        # Check if there's an appendix or other section after this chapter
        for _level, title, page in toc:
            if page > chapter_start and not _CHAPTER_PATTERN.match(title.strip()):
                # Only use this as end if it's after our chapter
                # and it's not a sub-section of the chapter
                if _APPENDIX_PATTERN.match(title.strip()):
                    chapter_end = page
                    break

    if chapter_end is None:
        # Chapter extends to end of document
        chapter_end = total_pages + 1

    return list(range(chapter_start, chapter_end))


def resolve_appendix(pdf_path: Path) -> list[int]:
    """Resolve appendix bookmarks to page numbers.

    Finds the first appendix bookmark and returns pages from there
    to the end of the document.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        List of 1-indexed page numbers for the appendix section.

    Raises:
        BookmarkError: If the PDF has no bookmarks or no appendix is found.
    """
    toc = _get_toc(pdf_path)
    total_pages = _get_total_pages(pdf_path)

    # Find the first appendix entry
    appendix_page = None
    for _level, title, page in toc:
        if _APPENDIX_PATTERN.match(title.strip()):
            appendix_page = page
            break

    if appendix_page is None:
        raise BookmarkError(
            "Appendix bookmark not found in PDF"
        )

    # Appendix extends to the end of the document
    return list(range(appendix_page, total_pages + 1))
