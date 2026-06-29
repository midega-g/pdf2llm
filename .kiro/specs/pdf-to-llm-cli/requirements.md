# Requirements Document

## Introduction

pdf2llm is a Python CLI tool for extracting PDF content into LLM-ready text files. It is designed as a Unix-style command-line application (similar to git, kubectl, aws) with flags instead of interactive prompts, making it scriptable and pipeline-friendly. The tool supports page range extraction, metadata headers, layout preservation, token-based chunking, and bookmark-based presets to prepare technical books, research papers, and documentation for AI-assisted workflows.

## Glossary

- **CLI**: Command-Line Interface — the primary user interaction method for pdf2llm
- **Extractor**: The component responsible for reading PDF files and converting pages to plain text
- **Chunker**: The component responsible for splitting extracted text into multiple files based on token count
- **Parser**: The component responsible for interpreting page range arguments (e.g., "1-10,25-40")
- **Metadata_Header**: A block of structured text prepended to output files containing source information
- **Page_Delimiter**: A visual separator inserted between extracted pages in the output
- **Bookmark**: A named destination within a PDF document (e.g., Table of Contents, Chapter, Appendix)
- **Token**: An approximate unit of text used by LLMs for context measurement (roughly 4 characters or 0.75 words)
- **Output_Namer**: The component responsible for generating default output file names from the PDF source name

## Requirements

### Requirement 1: PDF File Acceptance

**User Story:** As a user, I want to provide a PDF file path as a positional argument, so that I can extract its content without complex configuration.

#### Acceptance Criteria

1. WHEN a valid PDF file path is provided as the first positional argument, THE CLI SHALL open and process the file
2. IF the provided file path does not exist, THEN THE CLI SHALL display an error message stating the file was not found and exit with a non-zero status code
3. IF the provided file is not a valid PDF, THEN THE CLI SHALL display an error message stating the file is not a valid PDF and exit with a non-zero status code
4. IF no file path is provided, THEN THE CLI SHALL display usage information and exit with a non-zero status code

### Requirement 2: Full Page Extraction

**User Story:** As a user, I want to extract all pages from a PDF by default, so that I get the complete content without specifying page numbers.

#### Acceptance Criteria

1. WHEN no `--pages` flag is provided, THE Extractor SHALL extract all pages from the PDF in sequential order
2. WHEN all pages are extracted, THE Extractor SHALL include every page from page 1 through the final page of the document

### Requirement 3: Page Range Extraction

**User Story:** As a user, I want to specify page ranges and individual pages in any combination, so that I can target specific sections of a document.

#### Acceptance Criteria

1. WHEN a single page number is provided via `--pages N` or `-p N`, THE Extractor SHALL extract only page N
2. WHEN a range is provided via `--pages N-M` or `-p N-M`, THE Extractor SHALL extract pages N through M inclusive
3. WHEN multiple ranges and individual pages are provided via `--pages N-M,X,Y,A-B` or `-p N-M,X,Y,A-B`, THE Extractor SHALL extract all specified pages and ranges in the order given
4. IF a page number exceeds the total number of pages in the PDF, THEN THE CLI SHALL display an error message indicating the page is out of range and exit with a non-zero status code
5. IF the start page of a range is greater than the end page, THEN THE CLI SHALL display an error message indicating an invalid range and exit with a non-zero status code
6. WHEN the Parser receives a page range string, THE Parser SHALL produce a sorted, deduplicated list of individual page numbers
7. FOR ALL valid page range strings, parsing then formatting then parsing SHALL produce an equivalent list of page numbers (round-trip property)

### Requirement 4: Output File Naming

**User Story:** As a user, I want automatic output file naming based on the PDF name, so that I can quickly extract without specifying output paths.

#### Acceptance Criteria

1. WHEN no `--output` or `-o` flag is provided, THE Output_Namer SHALL generate a filename using the pattern `<pdf-basename>_llm.txt`
2. WHEN the `--output` or `-o` flag is provided with a filename, THE CLI SHALL write output to the specified filename
3. WHEN the `--output` or `-o` flag is provided with a path including directories, THE CLI SHALL create intermediate directories if they do not exist
4. IF the output file already exists, THEN THE CLI SHALL overwrite the existing file

### Requirement 5: Metadata Header

**User Story:** As a user, I want a metadata header in the output file, so that the LLM has context about the source document.

#### Acceptance Criteria

1. THE Extractor SHALL prepend a metadata header to every output file
2. THE Metadata_Header SHALL contain the source PDF filename
3. THE Metadata_Header SHALL contain the document title if available in PDF metadata
4. THE Metadata_Header SHALL contain the pages extracted (expressed as ranges)
5. THE Metadata_Header SHALL contain the total number of pages in the PDF
6. THE Metadata_Header SHALL contain the generation timestamp in ISO 8601 format
7. THE Metadata_Header SHALL be delimited by a line of 30 equal signs above and below

### Requirement 6: Page Delimiters

**User Story:** As a user, I want visible page delimiters in the output, so that the LLM can identify page boundaries.

#### Acceptance Criteria

1. THE Extractor SHALL insert a page delimiter before the content of each extracted page
2. THE Page_Delimiter SHALL contain the page number in the format "PAGE N"
3. THE Page_Delimiter SHALL be delimited by a line of 30 equal signs above and below

### Requirement 7: Layout Preservation

**User Story:** As a user, I want to preserve the original PDF layout in the extracted text, so that tables and structured content remain readable.

#### Acceptance Criteria

1. THE Extractor SHALL preserve the spatial layout of text on each page by default (layout is enabled by default)
2. WHEN the `--no-layout` flag is provided, THE Extractor SHALL extract text in reading order without spatial positioning

### Requirement 8: Progress Indicator

**User Story:** As a user, I want to see extraction progress, so that I know the tool is working on large PDFs.

#### Acceptance Criteria

1. WHILE extracting pages, THE CLI SHALL display a progress bar showing the percentage of pages processed
2. WHEN output is redirected to a pipe or file, THE CLI SHALL suppress the progress bar to avoid corrupting output
3. WHEN the `--quiet` or `-q` flag is provided, THE CLI SHALL suppress the progress bar

### Requirement 9: Verbose Mode

**User Story:** As a user, I want a verbose mode, so that I can see detailed information about the extraction process for debugging.

#### Acceptance Criteria

1. WHEN the `--verbose` or `-v` flag is provided, THE CLI SHALL display detailed information about each page being processed
2. WHEN the `--verbose` or `-v` flag is provided, THE CLI SHALL display the PDF metadata detected
3. WHEN the `--verbose` or `-v` flag is provided, THE CLI SHALL display the output file path being written
4. WHEN neither `--verbose` nor `--quiet` is provided, THE CLI SHALL display only the progress bar and final summary
5. WHEN extraction completes successfully, THE CLI SHALL display the total token count of the extracted content to stderr, unless `--quiet` is provided

### Requirement 10: Token-Based Chunking

**User Story:** As a user, I want to split output into token-limited chunks, so that I can feed content to LLMs with context window limits.

#### Acceptance Criteria

1. WHEN the `--chunk-size N` or `-c N` flag is provided, THE Chunker SHALL split output into multiple files each containing approximately N tokens or fewer
2. WHEN chunking is active, THE Chunker SHALL name output files using the pattern `<basename>_part1.txt`, `<basename>_part2.txt`, etc.
3. THE Chunker SHALL split only at page boundaries to preserve page integrity
4. IF the `--chunk-size` value is less than 100, THEN THE CLI SHALL display an error message indicating the chunk size is too small and exit with a non-zero status code
5. WHEN chunking is active, THE Chunker SHALL include the metadata header in each chunk file
6. FOR ALL chunk outputs, the concatenation of all chunks (excluding repeated metadata headers) SHALL equal the full extraction output (content preservation property)

### Requirement 11: Bookmark-Based Presets

**User Story:** As a user, I want to extract named sections using PDF bookmarks, so that I can quickly get specific parts like the Table of Contents or a chapter.

#### Acceptance Criteria

1. WHEN the `--toc` flag is provided, THE Extractor SHALL extract pages corresponding to the Table of Contents bookmark
2. WHEN the `--chapter N` flag is provided, THE Extractor SHALL extract pages corresponding to Chapter N as identified by PDF bookmarks
3. WHEN the `--appendix` flag is provided, THE Extractor SHALL extract pages corresponding to appendix bookmarks
4. IF the PDF does not contain bookmarks, THEN THE CLI SHALL display an error message stating bookmarks are not available and exit with a non-zero status code
5. IF the requested bookmark (chapter, toc, appendix) does not exist in the PDF, THEN THE CLI SHALL display an error message stating the requested section was not found and exit with a non-zero status code

### Requirement 12: Global Installation

**User Story:** As a developer, I want to install pdf2llm globally via pip, so that the command is available system-wide.

#### Acceptance Criteria

1. WHEN installed via `pip install -e .`, THE CLI SHALL register `pdf2llm` as a console entry point
2. WHEN installed, THE CLI SHALL be invocable as `pdf2llm` from any directory
3. THE CLI SHALL provide a `--version` flag that displays the current version number
4. THE CLI SHALL provide a `--help` flag that displays usage information with all available options

### Requirement 13: Cross-Platform Compatibility

**User Story:** As a user, I want pdf2llm to work on Linux, macOS, and Windows, so that I can use it regardless of my operating system.

#### Acceptance Criteria

1. THE CLI SHALL handle file paths using OS-appropriate path separators
2. THE CLI SHALL handle output encoding as UTF-8 on all platforms
3. THE CLI SHALL use OS-appropriate line endings in output files (LF on Linux/macOS, CRLF on Windows)

### Requirement 14: Help and Usage Information

**User Story:** As a user, I want clear help text, so that I can discover available options without reading documentation.

#### Acceptance Criteria

1. WHEN the `--help` or `-h` flag is provided, THE CLI SHALL display a description of the tool
2. WHEN the `--help` or `-h` flag is provided, THE CLI SHALL list all available flags with their short and long forms, descriptions, and default values
3. WHEN the `--help` or `-h` flag is provided, THE CLI SHALL display usage examples
4. IF an unrecognized flag is provided, THEN THE CLI SHALL display an error message with suggested corrections and exit with a non-zero status code

### Requirement 15: Project Documentation

**User Story:** As a developer, I want comprehensive project documentation, so that I can understand how to install, use, and deploy the tool.

#### Acceptance Criteria

1. THE CLI project SHALL include a README.md containing a project description, installation instructions, usage examples for all flags, and configuration details
2. THE CLI project SHALL include a deployment.md containing project creation commands, dependency setup steps, GitHub repository setup steps, and installation commands for end users
3. THE README.md SHALL include a table of all CLI flags with their short forms, long forms, descriptions, and defaults
