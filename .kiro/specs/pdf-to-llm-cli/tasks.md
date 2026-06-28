# Implementation Plan: pdf2llm CLI

## Overview

This implementation plan converts the pdf2llm CLI design into incremental coding tasks. The approach starts with project scaffolding and core interfaces, builds up the parser and formatter modules (which have no PDF dependencies), then implements extraction, chunking, bookmark resolution, and finally wires everything together in the CLI entry point. Property-based tests and unit tests are placed close to the code they validate.

## Tasks

- [x] 1. Set up project structure and core interfaces
  - [x] 1.1 Create project scaffolding with pyproject.toml and package layout
    - Create `pyproject.toml` with project metadata, dependencies (`pymupdf>=1.24.0`, `tqdm>=4.66.0`, `tiktoken>=0.7.0`), dev dependencies (`pytest>=8.0.0`, `hypothesis>=6.100.0`, `pytest-cov>=5.0.0`, `pre-commit>=3.7.0`, `ruff>=0.6.0`, `mypy>=1.11.0`), entry point (`pdf2llm = "pdf2llm.cli:main"`), hatchling build backend, ruff/mypy/pytest configuration
    - Create `src/pdf2llm/__init__.py` with `__version__ = "0.1.0"`
    - Create empty module files: `cli.py`, `parser.py`, `extractor.py`, `chunker.py`, `formatter.py`, `writer.py`, `bookmarks.py`
    - Create `tests/__init__.py` and `tests/conftest.py`
    - Create `.pre-commit-config.yaml` with ruff and mypy hooks
    - _Requirements: 12.1, 12.2_

  - [x] 1.2 Define custom exception classes and data models
    - Create `src/pdf2llm/exceptions.py` with `PDF2LLMError`, `PageRangeError`, `InvalidPDFError`, `ChunkSizeError`, `BookmarkError`
    - Add dataclasses `PDFMetadata`, `ExtractionResult`, `Chunk` to appropriate modules (or a shared `models.py`)
    - _Requirements: 3.4, 3.5, 10.4, 11.4, 11.5_

- [x] 2. Implement page range parser
  - [x] 2.1 Implement `parse_page_range` and `format_page_range` functions in `parser.py`
    - Parse strings like `"1-10,25,30-40"` into sorted, deduplicated list of 1-indexed page numbers
    - Validate: page numbers > 0, start ≤ end in ranges, all pages ≤ total_pages
    - Raise `PageRangeError` for invalid syntax, out-of-bounds, or inverted ranges
    - Implement `format_page_range` to compact a sorted list back into range string (e.g., `[1,2,3,5]` → `"1-3, 5"`)
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

  - [ ]* 2.2 Write property tests for page range parser (Properties 1-3)
    - **Property 1: Page range parser produces correct pages**
    - **Property 2: Parser output is sorted and deduplicated**
    - **Property 3: Page range round-trip**
    - **Validates: Requirements 3.2, 3.3, 3.6, 3.7**

  - [ ]* 2.3 Write unit tests for page range parser edge cases
    - Test single page, single range, mixed ranges, overlapping ranges
    - Test invalid syntax, out-of-bounds pages, inverted ranges (start > end)
    - Test page number = 0, negative numbers, non-numeric input
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

- [x] 3. Implement output formatter
  - [x] 3.1 Implement `format_metadata_header`, `format_page_delimiter`, and `format_document` in `formatter.py`
    - `format_metadata_header`: generates block with source filename, title (if available), pages extracted, total pages, ISO 8601 timestamp, bounded by 30 `=` signs
    - `format_page_delimiter`: generates `"PAGE N"` bounded by 30 `=` signs above and below
    - `format_document`: assembles full output with metadata header + page delimiters + page content
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 6.1, 6.2, 6.3_

  - [ ]* 3.2 Write property tests for formatter (Properties 5-6)
    - **Property 5: Metadata header completeness**
    - **Property 6: Page delimiter format**
    - **Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5, 5.7, 6.1, 6.2, 6.3**

  - [ ]* 3.3 Write unit tests for formatter
    - Test metadata header with and without title
    - Test page delimiter with various page numbers
    - Test full document assembly with multiple pages
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 6.1, 6.2, 6.3_

- [x] 4. Implement file writer and output naming
  - [x] 4.1 Implement `write_single`, `write_chunks`, and `default_output_name` in `writer.py`
    - `default_output_name`: returns `<pdf-stem>_llm.txt` in same directory as PDF
    - `write_single`: writes content to file with UTF-8 encoding, creates intermediate directories
    - `write_chunks`: writes numbered chunk files as `<basename>_part1.txt`, `<basename>_part2.txt`, etc.
    - Overwrite existing files without prompting
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 13.2_

  - [ ]* 4.2 Write property tests for output naming (Property 4) and chunk naming (Property 9)
    - **Property 4: Default output naming**
    - **Property 9: Chunk naming pattern**
    - **Validates: Requirements 4.1, 10.2**

  - [ ]* 4.3 Write unit tests for writer
    - Test default output naming with various PDF filenames
    - Test directory creation for nested output paths
    - Test file overwrite behavior
    - Test chunk file naming with different numbers of chunks
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 10.2_

- [x] 5. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement PDF extractor
  - [x] 6.1 Implement `extract_pages` and metadata reading in `extractor.py`
    - Open PDF with PyMuPDF, validate it's a real PDF (catch exceptions from fitz)
    - Read metadata: title from document info, total pages, filename
    - Extract text page-by-page using `page.get_text("text")` (layout mode) or `page.get_text()` (reading order)
    - Support `preserve_layout` flag (use `sort=True` and block-level text extraction for layout)
    - Invoke `progress_callback(current, total)` per page for progress reporting
    - Raise `FileNotFoundError` if path doesn't exist, `InvalidPDFError` if fitz can't open it
    - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 7.1, 7.2_

  - [ ]* 6.2 Write unit tests for extractor
    - Create a small test PDF fixture in conftest.py using PyMuPDF
    - Test extraction of all pages
    - Test extraction of specific pages
    - Test layout vs no-layout extraction
    - Test file not found and invalid PDF errors
    - Test metadata reading
    - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 7.1, 7.2_

- [x] 7. Implement token-based chunker
  - [x] 7.1 Implement `estimate_tokens` and `chunk_by_tokens` in `chunker.py`
    - `estimate_tokens`: use tiktoken with `cl100k_base` encoding to count tokens
    - `chunk_by_tokens`: iterate pages in order, accumulate until adding next page would exceed `max_tokens`, then start new chunk; prepend metadata header to each chunk; raise `ChunkSizeError` if max_tokens < 100
    - Return list of `Chunk` dataclass instances with content, page_numbers, token_count
    - _Requirements: 10.1, 10.3, 10.4, 10.5_

  - [ ]* 7.2 Write property tests for chunker (Properties 7-8)
    - **Property 7: Chunk constraints**
    - **Property 8: Chunk content preservation**
    - **Validates: Requirements 10.1, 10.3, 10.5, 10.6**

  - [ ]* 7.3 Write unit tests for chunker
    - Test chunking with pages that fit in one chunk
    - Test chunking that produces multiple chunks
    - Test that splits happen only at page boundaries
    - Test chunk size < 100 raises error
    - Test metadata header is included in each chunk
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5, 10.6_

- [x] 8. Implement bookmark resolution
  - [x] 8.1 Implement `resolve_toc`, `resolve_chapter`, and `resolve_appendix` in `bookmarks.py`
    - Use PyMuPDF's `doc.get_toc()` to retrieve bookmark outline tree
    - `resolve_toc`: find TOC bookmark, return page range from TOC start to first chapter start
    - `resolve_chapter`: find chapter N, return pages from chapter N start to chapter N+1 start (or document end)
    - `resolve_appendix`: find appendix bookmarks, return pages from first appendix to end
    - Raise `BookmarkError` if PDF has no bookmarks or requested section doesn't exist
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5_

  - [ ]* 8.2 Write unit tests for bookmark resolution
    - Create a test PDF with bookmarks in conftest.py
    - Test TOC resolution
    - Test chapter resolution for valid and invalid chapter numbers
    - Test appendix resolution
    - Test error when PDF has no bookmarks
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5_

- [x] 9. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 10. Implement CLI entry point and argument parsing
  - [x] 10.1 Implement `build_parser` and `main` in `cli.py`
    - Build argparse parser with: positional `pdf_path`, `--pages`/`-p`, `--output`/`-o`, `--chunk-size`/`-c`, `--no-layout`, `--verbose`/`-v`, `--quiet`/`-q`, `--toc`, `--chapter`, `--appendix`, `--version`, `--help`/`-h`
    - Add epilog with usage examples
    - In `main()`: parse args, validate file exists and is valid PDF, determine pages (from --pages, --toc, --chapter, --appendix, or all), extract, format, optionally chunk, write output
    - Handle progress bar: show tqdm if stdout is TTY and not --quiet; suppress if piped or --quiet
    - Handle verbose mode: print metadata, per-page info, output path
    - Catch all `PDF2LLMError` subclasses → print to stderr, exit 1
    - Catch unexpected errors → print to stderr, show traceback if --verbose, exit 2
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 8.1, 8.2, 8.3, 9.1, 9.2, 9.3, 9.4, 12.1, 12.3, 12.4, 14.1, 14.2, 14.3, 14.4_

  - [ ]* 10.2 Write integration tests for CLI
    - Test `pdf2llm --help` output contains all flags and examples
    - Test `pdf2llm --version` output
    - Test full extraction with a test PDF (no flags)
    - Test `--pages` flag with various ranges
    - Test `--output` flag
    - Test `--no-layout` flag
    - Test `--quiet` suppresses progress
    - Test `--verbose` shows detailed info
    - Test `--chunk-size` produces multiple files
    - Test error cases: missing file, invalid PDF, bad page range, bad chunk size
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 8.1, 8.2, 8.3, 9.1, 9.2, 9.3, 9.4, 12.3, 12.4, 14.1, 14.2, 14.3, 14.4_

- [x] 11. Create project documentation
  - [x] 11.1 Create README.md
    - Project description, installation instructions (`pip install -e .` and `uv pip install -e .`)
    - Usage examples for all flags and common workflows
    - Table of all CLI flags with short form, long form, description, and default
    - _Requirements: 15.1, 15.3_

  - [x] 11.2 Create deployment.md
    - Project creation commands (uv init, directory structure)
    - Dependency setup steps
    - GitHub repository setup steps
    - Installation commands for end users (`pip install pdf2llm`)
    - _Requirements: 15.2_

- [x] 12. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- The project uses `uv` for dependency management — run tests with `uv run pytest`
- Pre-commit hooks (ruff + mypy) enforce code quality on every commit

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["1.2"] },
    { "id": 2, "tasks": ["2.1", "3.1", "4.1"] },
    { "id": 3, "tasks": ["2.2", "2.3", "3.2", "3.3", "4.2", "4.3"] },
    { "id": 4, "tasks": ["6.1", "7.1", "8.1"] },
    { "id": 5, "tasks": ["6.2", "7.2", "7.3", "8.2"] },
    { "id": 6, "tasks": ["10.1"] },
    { "id": 7, "tasks": ["10.2", "11.1", "11.2"] }
  ]
}
```
