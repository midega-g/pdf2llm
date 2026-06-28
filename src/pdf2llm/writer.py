"""File output handling."""

from pathlib import Path

from pdf2llm.models import Chunk


def default_output_name(pdf_path: Path) -> Path:
    """Generate default output filename: <pdf-basename>_llm.txt in same directory as PDF."""
    return pdf_path.parent / f"{pdf_path.stem}_llm.txt"


def write_single(content: str, output_path: Path) -> None:
    """Write content to a single output file, creating directories as needed."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")


def write_chunks(chunks: list[Chunk], base_path: Path) -> list[Path]:
    """
    Write chunks to numbered files.

    Naming pattern: <basename>_part1.txt, <basename>_part2.txt, ...

    Returns:
        List of paths written
    """
    base_path.parent.mkdir(parents=True, exist_ok=True)
    stem = base_path.stem
    parent = base_path.parent

    paths_written: list[Path] = []
    for i, chunk in enumerate(chunks, start=1):
        chunk_path = parent / f"{stem}_part{i}.txt"
        chunk_path.write_text(chunk.content, encoding="utf-8")
        paths_written.append(chunk_path)

    return paths_written
