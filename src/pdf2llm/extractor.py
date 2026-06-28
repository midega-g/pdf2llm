"""PDF text extraction using PyMuPDF."""

from collections.abc import Callable
from pathlib import Path

import fitz

from pdf2llm.exceptions import InvalidPDFError
from pdf2llm.models import ExtractionResult, PDFMetadata


def extract_pages(
    pdf_path: Path,
    page_numbers: list[int],
    preserve_layout: bool = True,
    progress_callback: Callable[[int, int], None] | None = None,
) -> ExtractionResult:
    """
    Extract text from specified pages of a PDF.

    Args:
        pdf_path: Path to the PDF file
        page_numbers: 1-indexed page numbers to extract
        preserve_layout: Whether to preserve spatial layout
        progress_callback: Called with (current, total) for progress reporting

    Returns:
        ExtractionResult with page texts and metadata

    Raises:
        FileNotFoundError: PDF file does not exist
        InvalidPDFError: File is not a valid PDF
    """
    # Validate file exists
    if not pdf_path.exists():
        raise FileNotFoundError(f"File not found: {pdf_path}")

    # Attempt to open the PDF
    try:
        doc = fitz.open(str(pdf_path))
    except Exception as e:
        raise InvalidPDFError(f"Not a valid PDF: {pdf_path}") from e

    # Validate it's actually a PDF (fitz can open other formats)
    if not doc.is_pdf:
        doc.close()
        raise InvalidPDFError(f"Not a valid PDF: {pdf_path}")

    try:
        # Read metadata
        metadata = PDFMetadata(
            title=doc.metadata.get("title") or None,
            total_pages=doc.page_count,
            filename=pdf_path.stem,
        )

        # Extract text page-by-page
        total = len(page_numbers)
        pages: dict[int, str] = {}

        for idx, page_num in enumerate(page_numbers):
            # Convert 1-indexed to 0-indexed for PyMuPDF
            page_index = page_num - 1
            page = doc[page_index]

            if preserve_layout:
                # Layout mode: use "text" option which preserves spatial positioning
                text = page.get_text("text", sort=True)
            else:
                # Reading order: default extraction without layout preservation
                text = page.get_text()

            pages[page_num] = text

            # Report progress
            if progress_callback is not None:
                progress_callback(idx + 1, total)

    finally:
        doc.close()

    return ExtractionResult(pages=pages, metadata=metadata)
