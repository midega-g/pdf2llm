# Deployment Guide

This document covers project creation, dependency setup, development workflows, and publishing for the `pdf2llm` CLI tool.

## 1. Project Creation

The project was initialized using `uv` and follows the `src` layout convention:

```bash
# Initialize the project
uv init pdf2llm
cd pdf2llm

# Create the src layout
mkdir -p src/pdf2llm
mkdir -p tests
```

### Directory Structure

```
pdf2llm/
├── pyproject.toml
├── uv.lock
├── .pre-commit-config.yaml
├── README.md
├── deployment.md
├── src/
│   └── pdf2llm/
│       ├── __init__.py
│       ├── cli.py
│       ├── parser.py
│       ├── extractor.py
│       ├── chunker.py
│       ├── formatter.py
│       ├── writer.py
│       ├── bookmarks.py
│       ├── models.py
│       └── exceptions.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_parser.py
    ├── test_formatter.py
    ├── test_writer.py
    ├── test_chunker.py
    └── test_extractor.py
```

### pyproject.toml

The project uses [hatchling](https://hatch.pypa.io/) as the build backend:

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

[tool.hatch.build.targets.wheel]
packages = ["src/pdf2llm"]
```

The `[project.scripts]` section registers `pdf2llm` as a console entry point, making it available as a command after installation.

## 2. Dependency Setup

### Installing All Dependencies

```bash
# Install project with all extras (including dev dependencies)
uv sync --all-extras
```

This installs both runtime and development dependencies into the project's virtual environment.

### Runtime Dependencies

| Package | Purpose |
|---------|---------|
| `pymupdf>=1.24.0` | PDF text extraction with layout preservation |
| `tqdm>=4.66.0` | Progress bar display during extraction |
| `tiktoken>=0.7.0` | Token counting for chunk size estimation |

### Development Dependencies

Defined under `[project.optional-dependencies.dev]`:

| Package | Purpose |
|---------|---------|
| `pytest>=8.0.0` | Test runner |
| `hypothesis>=6.100.0` | Property-based testing |
| `pytest-cov>=5.0.0` | Code coverage reporting |
| `pre-commit>=3.7.0` | Git hook management for code quality |
| `ruff>=0.6.0` | Fast Python linter and formatter |
| `mypy>=1.11.0` | Static type checking |

### Adding New Dependencies

```bash
# Add a runtime dependency
uv add <package-name>

# Add a dev dependency
uv add --optional dev <package-name>
```

## 3. Development Setup

### Pre-commit Hooks

The project uses pre-commit hooks for automated code quality checks on every commit:

```bash
# Install pre-commit hooks
uv run pre-commit install
```

Configured hooks (`.pre-commit-config.yaml`):

- **ruff** — linting with auto-fix (`--fix`)
- **ruff-format** — code formatting
- **mypy** — static type checking (with `types-tqdm` stubs)

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage report
uv run pytest --cov=pdf2llm --cov-report=term-missing

# Run a specific test file
uv run pytest tests/test_parser.py

# Run property-based tests only
uv run pytest -k "hypothesis"
```

### Linting and Formatting

```bash
# Check for lint errors
uv run ruff check src/ tests/

# Auto-fix lint errors
uv run ruff check --fix src/ tests/

# Format code
uv run ruff format src/ tests/

# Type checking
uv run mypy src/pdf2llm/
```

## 4. GitHub Repository Setup

```bash
# Initialize git repository
git init

# Create .gitignore
cat << 'EOF' > .gitignore
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.venv/
.mypy_cache/
.pytest_cache/
.ruff_cache/
*.egg
EOF

# Initial commit
git add .
git commit -m "Initial commit: pdf2llm CLI tool"

# Create repository on GitHub (using GitHub CLI)
gh repo create pdf2llm --public --source=. --push

# Or manually add remote and push
git remote add origin https://github.com/<username>/pdf2llm.git
git branch -M main
git push -u origin main
```

## 5. Building and Publishing

### Building the Package

```bash
# Build source distribution and wheel
uv build
```

This produces files in `dist/`:
- `pdf2llm-0.1.0.tar.gz` (source distribution)
- `pdf2llm-0.1.0-py3-none-any.whl` (wheel)

### Publishing to PyPI

```bash
# First time: configure PyPI credentials
# Create an API token at https://pypi.org/manage/account/token/

# Publish using uv
uv publish

# Or publish using twine
uv run pip install twine
uv run twine upload dist/*
```

### Publishing to Test PyPI (Recommended First)

```bash
# Publish to Test PyPI for validation
uv publish --index-url https://test.pypi.org/legacy/

# Install from Test PyPI to verify
pip install --index-url https://test.pypi.org/simple/ pdf2llm
```

### Version Bumping

Update the version in `src/pdf2llm/__init__.py` and `pyproject.toml`:

```python
# src/pdf2llm/__init__.py
__version__ = "0.2.0"
```

```toml
# pyproject.toml
[project]
version = "0.2.0"
```

## 6. Installation for End Users

### From PyPI (After Publishing)

```bash
# Install with pip
pip install pdf2llm

# Install with uv
uv pip install pdf2llm
```

### From Source (Development)

```bash
# Clone the repository
git clone https://github.com/<username>/pdf2llm.git
cd pdf2llm

# Install in editable mode with dev dependencies
uv sync --all-extras

# Or install with pip in editable mode
pip install -e ".[dev]"
```

### Using pipx (Isolated Install)

```bash
# Install globally in an isolated environment
pipx install pdf2llm
```

## 7. Verification

After installation, verify that everything works:

```bash
# Check the version
pdf2llm --version
# Expected output: pdf2llm 0.1.0

# Display help information
pdf2llm --help

# Test with a PDF file
pdf2llm document.pdf

# Test with page range
pdf2llm document.pdf --pages 1-5

# Test with chunking
pdf2llm document.pdf --chunk-size 4000
```

### Troubleshooting

If `pdf2llm` is not found after installation:

1. Ensure the installation directory is in your `PATH`
2. For pip installs, check `pip show pdf2llm` for the installation location
3. Try running as a module: `python -m pdf2llm`
4. For uv projects, use `uv run pdf2llm` within the project directory
