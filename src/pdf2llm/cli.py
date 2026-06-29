"""CLI entry point and argument parsing."""

import argparse
import sys
import traceback
from pathlib import Path

from pdf2llm import __version__
from pdf2llm.bookmarks import resolve_appendix, resolve_chapter, resolve_toc
from pdf2llm.chunker import chunk_by_tokens, estimate_tokens
from pdf2llm.exceptions import PDF2LLMError
from pdf2llm.extractor import extract_pages
from pdf2llm.formatter import format_document, format_metadata_header
from pdf2llm.parser import format_page_range, parse_page_range
from pdf2llm.writer import default_output_name, write_chunks, write_single


EPILOG = """\
Examples:
  pdf2llm book.pdf                     Extract all pages
  pdf2llm book.pdf -p 1-10,25          Extract specific pages
  pdf2llm book.pdf -o output.txt       Custom output path
  pdf2llm book.pdf -c 4000             Split into 4000-token chunks
  pdf2llm book.pdf --toc               Extract table of contents
  pdf2llm book.pdf --chapter 3         Extract chapter 3
  pdf2llm book.pdf --no-layout         Disable layout preservation
"""


def build_parser() -> argparse.ArgumentParser:
    """Construct the argument parser with all flags."""
    parser = argparse.ArgumentParser(
        prog="pdf2llm",
        description="Extract PDF content into LLM-ready text files.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "pdf_path",
        type=Path,
        help="Path to the PDF file to extract",
    )
    parser.add_argument(
        "--pages", "-p",
        type=str,
        default=None,
        help="Page range to extract (e.g., '1-10,25,30-40')",
    )
    parser.add_argument(
        "--output", "-o",
        type=Path,
        default=None,
        help="Output file path (default: <pdf-basename>_llm.txt)",
    )
    parser.add_argument(
        "--chunk-size", "-c",
        type=int,
        default=None,
        metavar="N",
        help="Split output into chunks of approximately N tokens",
    )
    parser.add_argument(
        "--no-layout",
        action="store_true",
        default=False,
        help="Disable layout preservation (extract in reading order)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        default=False,
        help="Show detailed extraction information",
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        default=False,
        help="Suppress progress bar and non-essential output",
    )
    parser.add_argument(
        "--toc",
        action="store_true",
        default=False,
        help="Extract table of contents pages (using PDF bookmarks)",
    )
    parser.add_argument(
        "--chapter",
        type=int,
        default=None,
        metavar="N",
        help="Extract chapter N (using PDF bookmarks)",
    )
    parser.add_argument(
        "--appendix",
        action="store_true",
        default=False,
        help="Extract appendix pages (using PDF bookmarks)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"pdf2llm {__version__}",
    )

    return parser


def main() -> int:
    """Parse arguments and orchestrate extraction. Returns exit code."""
    parser = build_parser()
    args = parser.parse_args()

    try:
        pdf_path: Path = args.pdf_path

        # Validate file exists
        if not pdf_path.exists():
            raise FileNotFoundError(f"File not found: {pdf_path}")

        # Validate it's a file (not a directory)
        if not pdf_path.is_file():
            raise FileNotFoundError(f"File not found: {pdf_path}")

        # Determine page numbers
        if args.toc:
            page_numbers = resolve_toc(pdf_path)
        elif args.chapter is not None:
            page_numbers = resolve_chapter(pdf_path, args.chapter)
        elif args.appendix:
            page_numbers = resolve_appendix(pdf_path)
        elif args.pages:
            # Need total_pages for validation — open PDF briefly
            import fitz

            try:
                doc = fitz.open(str(pdf_path))
            except Exception as e:
                from pdf2llm.exceptions import InvalidPDFError

                raise InvalidPDFError(f"Not a valid PDF: {pdf_path}") from e

            if not doc.is_pdf:
                doc.close()
                from pdf2llm.exceptions import InvalidPDFError

                raise InvalidPDFError(f"Not a valid PDF: {pdf_path}")

            total_pages = doc.page_count
            doc.close()
            page_numbers = parse_page_range(args.pages, total_pages)
        else:
            # Extract all pages — need total page count
            import fitz

            try:
                doc = fitz.open(str(pdf_path))
            except Exception as e:
                from pdf2llm.exceptions import InvalidPDFError

                raise InvalidPDFError(f"Not a valid PDF: {pdf_path}") from e

            if not doc.is_pdf:
                doc.close()
                from pdf2llm.exceptions import InvalidPDFError

                raise InvalidPDFError(f"Not a valid PDF: {pdf_path}")

            total_pages = doc.page_count
            doc.close()
            page_numbers = list(range(1, total_pages + 1))

        # Set up progress callback
        progress_callback = None
        if sys.stderr.isatty() and not args.quiet:
            try:
                from tqdm import tqdm

                pbar = tqdm(total=len(page_numbers), desc="Extracting", file=sys.stderr)

                def progress_callback(current: int, total: int) -> None:
                    pbar.update(1)

            except ImportError:
                pass

        # Extract pages
        preserve_layout = not args.no_layout
        result = extract_pages(
            pdf_path=pdf_path,
            page_numbers=page_numbers,
            preserve_layout=preserve_layout,
            progress_callback=progress_callback,
        )

        # Close progress bar if it was created
        if progress_callback is not None:
            pbar.close()  # type: ignore[possibly-undefined]

        # Verbose: print metadata info
        if args.verbose:
            print(f"Source: {pdf_path.name}", file=sys.stderr)
            if result.metadata.title:
                print(f"Title: {result.metadata.title}", file=sys.stderr)
            print(f"Total pages: {result.metadata.total_pages}", file=sys.stderr)
            print(f"Pages extracted: {len(page_numbers)}", file=sys.stderr)
            print(f"Layout preservation: {preserve_layout}", file=sys.stderr)

        # Format the output
        pages_extracted_str = format_page_range(page_numbers)
        formatted = format_document(result, pages_extracted_str)

        # Estimate and display token count
        total_tokens = estimate_tokens(formatted)
        if not args.quiet:
            print(f"Tokens: {total_tokens:,}", file=sys.stderr)

        # Determine output path
        output_path = args.output if args.output else default_output_name(pdf_path)

        # Write output
        if args.chunk_size is not None:
            # Build metadata header for chunks
            from datetime import datetime, timezone

            timestamp = datetime.now(timezone.utc).isoformat()
            metadata_header = format_metadata_header(
                filename=result.metadata.filename,
                title=result.metadata.title,
                pages_extracted=pages_extracted_str,
                total_pages=result.metadata.total_pages,
                timestamp=timestamp,
            )
            chunks = chunk_by_tokens(
                pages=result.pages,
                max_tokens=args.chunk_size,
                metadata_header=metadata_header,
            )
            paths_written = write_chunks(chunks, output_path)

            if args.verbose:
                print(f"Chunks written: {len(paths_written)}", file=sys.stderr)
                for p in paths_written:
                    print(f"  {p}", file=sys.stderr)
        else:
            write_single(formatted, output_path)

            if args.verbose:
                print(f"Output: {output_path}", file=sys.stderr)

        return 0

    except (FileNotFoundError, PDF2LLMError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    except Exception as e:
        print(f"Error: Unexpected error: {e}", file=sys.stderr)
        if args.verbose:
            traceback.print_exc(file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
