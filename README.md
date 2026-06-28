# pdf2llm

Extract PDF content into LLM-ready text files.

pdf2llm is a Python CLI tool that converts PDF documents into clean, structured text files optimized for use with Large Language Models. It handles page range extraction, metadata headers, layout preservation, token-based chunking, and bookmark-based presets — all from a single command.

## Features

- **Page range extraction** — target specific pages, ranges, or combinations (`-p 1-10,25,30-40`)
- **Metadata headers** — prepends source info (filename, title, pages, timestamp) for LLM context
- **Layout preservation** — maintains spatial positioning of tables and structured content
- **Token-based chunking** — splits output into LLM-friendly chunks at page boundaries
- **Bookmark presets** — extract TOC, chapters, or appendix sections by name
- **Progress indicator** — tqdm-powered progress bar for large documents
- **Scriptable** — Unix-style flags, stderr for errors, clean stdout for piping

## Installation

### End users

```bash
pip install pdf2llm
```

### Development

```bash
# Clone the repository
git clone https://github.com/your-username/pdf2llm.git
cd pdf2llm

# Install in editable mode with pip
pip install -e ".[dev]"

# Or with uv (recommended)
uv pip install -e ".[dev]"
```

### Requirements

- Python 3.11+
- PyMuPDF, tqdm, tiktoken (installed automatically)

## Quick Start

```bash
# Extract all pages from a PDF
pdf2llm book.pdf

# Extract specific pages
pdf2llm book.pdf -p 1-10,25

# Save to a custom output path
pdf2llm book.pdf -o output.txt

# Split into token-limited chunks for LLM context windows
pdf2llm book.pdf -c 4000
```

## CLI Flags

| Short | Long | Description | Default |
|-------|------|-------------|---------|
| | `pdf_path` | Path to the PDF file (positional argument) | Required |
| `-p` | `--pages` | Page range to extract (e.g., `"1-10,25,30-40"`) | All pages |
| `-o` | `--output` | Output file path | `<name>_llm.txt` |
| `-c` | `--chunk-size` | Split output into chunks of approximately N tokens | No chunking |
| | `--no-layout` | Disable layout preservation (extract in reading order) | Layout enabled |
| `-v` | `--verbose` | Show detailed extraction information | Off |
| `-q` | `--quiet` | Suppress progress bar and non-essential output | Off |
| | `--toc` | Extract table of contents pages (using PDF bookmarks) | Off |
| | `--chapter N` | Extract chapter N (using PDF bookmarks) | Off |
| | `--appendix` | Extract appendix pages (using PDF bookmarks) | Off |
| | `--version` | Show version number and exit | |
| `-h` | `--help` | Show help message and exit | |

## Usage Examples

### Basic extraction

```bash
# Extract all pages (output: book_llm.txt)
pdf2llm book.pdf

# Extract with custom output path
pdf2llm book.pdf -o ~/notes/book_extracted.txt
```

### Page ranges

```bash
# Single page
pdf2llm paper.pdf -p 5

# Page range
pdf2llm paper.pdf -p 1-20

# Mixed ranges and individual pages
pdf2llm paper.pdf -p 1-10,25,30-40
```

### Token-based chunking

```bash
# Split into ~4000 token chunks (for GPT context windows)
pdf2llm large-book.pdf -c 4000

# Outputs: large-book_llm_part1.txt, large-book_llm_part2.txt, ...
```

### Bookmark presets

```bash
# Extract table of contents
pdf2llm textbook.pdf --toc

# Extract chapter 3
pdf2llm textbook.pdf --chapter 3

# Extract appendix
pdf2llm textbook.pdf --appendix
```

### Layout and output control

```bash
# Disable layout preservation (plain reading order)
pdf2llm report.pdf --no-layout

# Quiet mode (suppress progress bar)
pdf2llm book.pdf -q

# Verbose mode (show metadata, page info, output paths)
pdf2llm book.pdf -v

# Combine flags
pdf2llm book.pdf -p 1-50 -c 4000 -v -o output.txt
```

### Piping and scripting

```bash
# Progress bar auto-suppresses when piped
pdf2llm book.pdf | head -100

# Use in shell scripts
pdf2llm report.pdf -q -o /tmp/report.txt && echo "Done"
```

## Output Format

pdf2llm produces structured text with a metadata header and page delimiters:

```
==============================
Source: book.pdf
Title: Example Book
Pages extracted: 1-10
Total pages: 200
Generated: 2024-01-15T10:30:00+00:00
==============================

==============================
PAGE 1
==============================
[page 1 content]

==============================
PAGE 2
==============================
[page 2 content]
```

## Development

### Setup

```bash
# Clone and install with dev dependencies
git clone https://github.com/your-username/pdf2llm.git
cd pdf2llm
uv pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

### Running tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=pdf2llm --cov-report=term-missing

# Run property-based tests only
uv run pytest tests/test_properties.py
```

### Code quality

Pre-commit hooks run automatically on each commit:

- **ruff** — linting and formatting
- **mypy** — static type checking

```bash
# Run hooks manually
pre-commit run --all-files
```

### Project structure

```
pdf2llm/
├── src/pdf2llm/
│   ├── __init__.py       # Package version
│   ├── cli.py            # Entry point, argument parsing
│   ├── parser.py         # Page range parsing
│   ├── extractor.py      # PDF text extraction
│   ├── chunker.py        # Token-based splitting
│   ├── formatter.py      # Metadata headers, page delimiters
│   ├── writer.py         # File output handling
│   └── bookmarks.py      # PDF bookmark resolution
├── tests/
├── pyproject.toml
└── .pre-commit-config.yaml
```

## License

MIT
