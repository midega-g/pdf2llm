# Design Document: pdf2llm CLI

## Overview

pdf2llm is a Python CLI tool that extracts PDF content into LLM-ready text files. It follows Unix-style conventions (flags over prompts), making it scriptable and pipeline-friendly. The tool uses `uv` for dependency management, includes pre-commit hooks for code quality, and installs as a global console entry point.

The design prioritizes:
- **Simplicity**: Sensible defaults (extract all pages, auto-name output, layout on)
- **Composability**: Flags for page ranges, chunking, verbosity — all combinable
- **Correctness**: Validated inputs, clear error messages, non-zero exit codes on failure
- **Extensibility**: Modular architecture that supports future commands (`summarize`, `embed`, `index`)

### Technology Choices

| Concern | Choice | Rationale |
|---------|--------|-----------|
| PDF extraction | PyMuPDF (fitz) | Fast, layout-preserving text extraction, cross-platform, MIT license |
| Argument parsing | argparse | Standard library, no extra dependencies, full Unix convention support |
| Progress bar | tqdm | De facto standard, auto-detects TTY, minimal overhead |
| Token estimation | tiktoken | OpenAI's tokenizer, accurate counts for LLM context windows |
| Package management | uv | Fast, modern Python package manager with lockfile support |
| Code quality | pre-commit (ruff, mypy) | Fast linting/formatting, type checking |
| Testing | pytest + hypothesis | Property-based testing for parser and chunker correctness |

## Architecture

```mermaid
graph TD
    A[User] -->|"pdf2llm book.pdf --pages 1-10"| B[CLI Entry Point]
    B --> C[Argument Parser]
    C --> D{Validation}
    D -->|Invalid| E[Error + Exit 1]
    D -->|Valid| F[Page Range Parser]
    F --> G[PDF Extractor]
    G --> H{Chunking?}
    H -->|No| I[Output Writer]
    H -->|Yes| J[Chunker]
    J --> I
    I --> K[File System]
    
    G -->|Progress| L[Progress Bar / tqdm]
    G -->|Verbose| M[Logger]
```

### Data Flow

1. **Input**: User provides PDF path + optional flags
2. **Parse**: argparse validates flags, page range parser produces page list
3. **Extract**: PyMuPDF opens PDF, extracts text page-by-page with optional layout
4. **Format**: Metadata header prepended, page delimiters inserted
5. **Chunk** (optional): Token counter splits at page boundaries
6. **Write**: Output written to file(s)

## Components and Interfaces

### Module Structure

```
pdf2llm/
├── pyproject.toml          # Project metadata, dependencies, entry point
├── uv.lock                 # Locked dependencies
├── .pre-commit-config.yaml # Pre-commit hooks configuration
├── README.md
├── deployment.md
├── src/
│   └── pdf2llm/
│       ├── __init__.py     # Package init, version
│       ├── cli.py          # Entry point, argument parsing
│       ├── parser.py       # Page range parsing and validation
│       ├── extractor.py    # PDF text extraction
│       ├── chunker.py      # Token-based splitting
│       ├── formatter.py    # Metadata header, page delimiters
│       ├── writer.py       # File output handling
│       └── bookmarks.py    # PDF bookmark resolution
└── tests/
    ├── __init__.py
    ├── conftest.py         # Shared fixtures
    ├── test_parser.py      # Page range parser tests
    ├── test_extractor.py   # Extraction tests
    ├── test_chunker.py     # Chunking tests
    ├── test_formatter.py   # Formatting tests
    ├── test_cli.py         # Integration CLI tests
    └── test_properties.py  # Property-based tests
```

### Component Interfaces

#### `cli.py` — Entry Point

```python
def main() -> int:
    """Parse arguments and orchestrate extraction. Returns exit code."""
    ...

def build_parser() -> argparse.ArgumentParser:
    """Construct the argument parser with all flags."""
    ...
```

**Responsibilities**: Argument parsing, validation orchestration, exit code management, progress/verbose mode selection.

#### `parser.py` — Page Range Parser

```python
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
    ...

def format_page_range(pages: list[int]) -> str:
    """
    Format a list of page numbers back into a compact range string.
    
    Args:
        pages: Sorted list of page numbers
    
    Returns:
        Compact string like "1-10, 25, 30-40"
    """
    ...
```

**Responsibilities**: Parsing page range strings, validation (bounds, ordering), deduplication, formatting for metadata display.

#### `extractor.py` — PDF Text Extraction

```python
@dataclass
class ExtractionResult:
    pages: dict[int, str]         # page_number -> extracted_text
    metadata: PDFMetadata
    
@dataclass
class PDFMetadata:
    title: str | None
    total_pages: int
    filename: str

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
    ...

def has_bookmarks(pdf_path: Path) -> bool:
    """Check if a PDF contains bookmarks/outlines."""
    ...
```

**Responsibilities**: Opening PDFs, extracting text with/without layout, reading metadata, progress reporting.

#### `bookmarks.py` — Bookmark Resolution

```python
def resolve_toc(pdf_path: Path) -> list[int]:
    """Resolve Table of Contents bookmark to page numbers."""
    ...

def resolve_chapter(pdf_path: Path, chapter_num: int) -> list[int]:
    """Resolve a chapter bookmark to page numbers."""
    ...

def resolve_appendix(pdf_path: Path) -> list[int]:
    """Resolve appendix bookmarks to page numbers."""
    ...
```

**Responsibilities**: Reading PDF outline/bookmark tree, mapping named sections to page ranges.

#### `formatter.py` — Output Formatting

```python
def format_metadata_header(
    filename: str,
    title: str | None,
    pages_extracted: str,
    total_pages: int,
    timestamp: str,
) -> str:
    """Generate the metadata header block."""
    ...

def format_page_delimiter(page_number: int) -> str:
    """Generate a page delimiter line."""
    ...

def format_document(
    result: ExtractionResult,
    pages_extracted_str: str,
) -> str:
    """Assemble the full output document with header and delimiters."""
    ...
```

**Responsibilities**: Metadata header generation, page delimiter formatting, full document assembly.

#### `chunker.py` — Token-Based Chunking

```python
@dataclass
class Chunk:
    content: str
    page_numbers: list[int]
    token_count: int

def estimate_tokens(text: str) -> int:
    """Estimate token count for a text string using tiktoken."""
    ...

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
    ...
```

**Responsibilities**: Token estimation, page-boundary splitting, chunk file naming.

#### `writer.py` — File Output

```python
def write_single(content: str, output_path: Path) -> None:
    """Write content to a single output file, creating directories as needed."""
    ...

def write_chunks(chunks: list[Chunk], base_path: Path) -> list[Path]:
    """
    Write chunks to numbered files.
    
    Naming pattern: <basename>_part1.txt, <basename>_part2.txt, ...
    
    Returns:
        List of paths written
    """
    ...

def default_output_name(pdf_path: Path) -> Path:
    """Generate default output filename: <pdf-basename>_llm.txt"""
    ...
```

**Responsibilities**: File writing, directory creation, output naming, encoding handling.

## Data Models

### CLI Arguments (Namespace)

```python
@dataclass
class CLIArgs:
    pdf_path: Path              # Positional: path to PDF
    pages: str | None           # --pages / -p: page range string
    output: Path | None         # --output / -o: output file path
    chunk_size: int | None      # --chunk-size / -c: tokens per chunk
    no_layout: bool             # --no-layout: disable layout preservation
    verbose: bool               # --verbose / -v
    quiet: bool                 # --quiet / -q
    toc: bool                   # --toc: extract table of contents
    chapter: int | None         # --chapter N: extract chapter N
    appendix: bool              # --appendix: extract appendices
    version: bool               # --version: show version
```

### PDF Metadata

```python
@dataclass
class PDFMetadata:
    title: str | None           # From PDF document info
    total_pages: int            # Total page count
    filename: str               # Original PDF filename (stem)
```

### Extraction Result

```python
@dataclass
class ExtractionResult:
    pages: dict[int, str]       # page_number (1-indexed) -> extracted text
    metadata: PDFMetadata       # PDF metadata
```

### Chunk

```python
@dataclass
class Chunk:
    content: str                # Full text content including metadata header
    page_numbers: list[int]     # Pages contained in this chunk
    token_count: int            # Estimated token count
```

### Custom Exceptions

```python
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
```

### Configuration Files

**pyproject.toml** (key sections):

```toml
[project]
name = "pdf2llm"
version = "0.1.0"
description = "Extract PDF content into LLM-ready text files"
requires-python = ">=3.11"
dependencies = [
    "pymupdf>=1.24.0",
    "tqdm>=4.66.0",
    "tiktoken>=0.7.0",
]

[project.scripts]
pdf2llm = "pdf2llm.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "UP"]

[tool.mypy]
python_version = "3.11"
strict = true

[tool.pytest.ini_options]
testpaths = ["tests"]
```

**.pre-commit-config.yaml**:

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.6.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.11.0
    hooks:
      - id: mypy
        additional_dependencies: [types-tqdm]
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Page range parser produces correct pages

*For any* combination of valid page range specifications (single pages, ranges, and mixed), parsing the range string SHALL produce a list containing exactly the specified page numbers (N through M inclusive for ranges, individual numbers for singles).

**Validates: Requirements 3.2, 3.3**

### Property 2: Parser output is sorted and deduplicated

*For any* valid page range string (including overlapping ranges and repeated page numbers), the parser SHALL produce a sorted list with no duplicate entries.

**Validates: Requirements 3.6**

### Property 3: Page range round-trip

*For any* valid page range string, parsing it into a page list, formatting the list back into a range string, and parsing again SHALL produce an equivalent list of page numbers.

**Validates: Requirements 3.7**

### Property 4: Default output naming

*For any* valid PDF filename, the default output name SHALL equal the PDF stem (filename without extension) concatenated with `_llm.txt`.

**Validates: Requirements 4.1**

### Property 5: Metadata header completeness

*For any* extraction result with a filename, optional title, page list, and total page count, the formatted metadata header SHALL contain the source filename, pages extracted string, total pages value, an ISO 8601 timestamp, and be bounded by lines of exactly 30 equal signs. When a title is provided, it SHALL appear in the header.

**Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5, 5.7**

### Property 6: Page delimiter format

*For any* page number N, the formatted page delimiter SHALL contain the text "PAGE N" and be bounded by lines of exactly 30 equal signs above and below.

**Validates: Requirements 6.1, 6.2, 6.3**

### Property 7: Chunk constraints

*For any* set of pages and valid chunk size N (≥ 100), each produced chunk SHALL have a token count ≤ N, contain only complete pages (no page split across chunks), and begin with the metadata header.

**Validates: Requirements 10.1, 10.3, 10.5**

### Property 8: Chunk content preservation

*For any* set of pages, chunking then concatenating all chunks (with repeated metadata headers removed) SHALL produce content identical to the un-chunked full extraction output.

**Validates: Requirements 10.6**

### Property 9: Chunk naming pattern

*For any* base filename and number of chunks K, the chunk file names SHALL follow the pattern `<basename>_part1.txt` through `<basename>_partK.txt` with sequential numbering starting at 1.

**Validates: Requirements 10.2**

## Error Handling

### Error Strategy

All errors use custom exception types inheriting from `PDF2LLMError`. The CLI catches these at the top level and translates them into user-friendly messages with non-zero exit codes.

### Error Categories

| Error Type | Trigger | Exit Code | User Message Format |
|-----------|---------|-----------|-------------------|
| `FileNotFoundError` | PDF path doesn't exist | 1 | `Error: File not found: {path}` |
| `InvalidPDFError` | File isn't a valid PDF | 1 | `Error: Not a valid PDF: {path}` |
| `PageRangeError` | Invalid range syntax, out-of-bounds, inverted range | 1 | `Error: Invalid page range: {detail}` |
| `ChunkSizeError` | Chunk size < 100 | 1 | `Error: Chunk size must be at least 100 tokens` |
| `BookmarkError` | No bookmarks or section not found | 1 | `Error: {detail}` |
| Unexpected error | Unhandled exception | 2 | `Error: Unexpected error: {message}` |

### Error Handling Flow

```mermaid
graph TD
    A[CLI Entry] --> B{File exists?}
    B -->|No| C[FileNotFoundError → exit 1]
    B -->|Yes| D{Valid PDF?}
    D -->|No| E[InvalidPDFError → exit 1]
    D -->|Yes| F{Args valid?}
    F -->|No| G[PageRangeError/ChunkSizeError → exit 1]
    F -->|Yes| H[Extract]
    H -->|Success| I[Write output → exit 0]
    H -->|Bookmark error| J[BookmarkError → exit 1]
    H -->|Unexpected| K[Log traceback if verbose → exit 2]
```

### Design Decisions

- **Fail fast**: Validate all inputs before starting extraction. Don't extract 100 pages only to fail on write.
- **No partial output**: If extraction fails mid-way, don't leave partial files on disk.
- **Verbose tracebacks**: In `--verbose` mode, print the full Python traceback for debugging. In normal mode, print only the user-friendly message.
- **stderr for errors**: All error messages go to stderr, keeping stdout clean for piping.

## Testing Strategy

### Testing Framework

- **Unit tests**: pytest
- **Property-based tests**: hypothesis (pytest-hypothesis plugin)
- **Coverage**: pytest-cov with 90% target

### Test Organization

```
tests/
├── conftest.py          # Fixtures: sample PDFs, temp directories
├── test_parser.py       # Unit + property tests for page range parser
├── test_formatter.py    # Unit + property tests for metadata/delimiter formatting
├── test_chunker.py      # Unit + property tests for token chunking
├── test_writer.py       # Unit tests for file output
├── test_extractor.py    # Integration tests with real PDFs
├── test_bookmarks.py    # Integration tests for bookmark resolution
├── test_cli.py          # End-to-end CLI integration tests
└── test_properties.py   # Property-based tests (all properties consolidated)
```

### Property-Based Testing Configuration

- Library: **hypothesis** (Python's standard PBT library)
- Minimum iterations: 100 per property (`@settings(max_examples=100)`)
- Each property test tagged with a comment referencing the design property
- Tag format: `# Feature: pdf-to-llm-cli, Property {number}: {title}`

### Test Categories

**Property-based tests** (verify universal correctness):
- Page range parser: correctness, sorted/dedup, round-trip (Properties 1-3)
- Output naming (Property 4)
- Metadata header completeness (Property 5)
- Page delimiter format (Property 6)
- Chunk constraints (Property 7)
- Chunk content preservation (Property 8)
- Chunk naming (Property 9)

**Unit tests** (verify specific examples and edge cases):
- File not found error message
- Invalid PDF detection
- No-arguments usage display
- Default extraction (all pages)
- --output flag behavior
- --no-layout flag behavior
- --quiet and --verbose flag behavior
- --version output
- --help content
- Chunk size < 100 rejection
- Out-of-bounds page error
- Inverted range error

**Integration tests** (verify end-to-end behavior):
- Full extraction of a real multi-page PDF
- Layout preservation with tables
- Bookmark resolution (TOC, chapters, appendix)
- Progress bar display/suppression
- Cross-platform path handling

### Running Tests

```bash
# All tests
uv run pytest

# Property tests only
uv run pytest tests/test_properties.py

# With coverage
uv run pytest --cov=pdf2llm --cov-report=term-missing

# Quick check (no slow integration tests)
uv run pytest -m "not integration"
```

### Development Dependencies

```toml
[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "hypothesis>=6.100.0",
    "pytest-cov>=5.0.0",
    "pre-commit>=3.7.0",
    "ruff>=0.6.0",
    "mypy>=1.11.0",
]
```

