"""Unit tests for the writer module."""

from pathlib import Path

import pytest

from pdf2llm.models import Chunk
from pdf2llm.writer import default_output_name, write_chunks, write_single


class TestDefaultOutputName:
    """Tests for default_output_name function."""

    def test_simple_pdf_name(self, tmp_path: Path) -> None:
        pdf_path = tmp_path / "document.pdf"
        result = default_output_name(pdf_path)
        assert result == tmp_path / "document_llm.txt"

    def test_pdf_with_spaces_in_name(self, tmp_path: Path) -> None:
        pdf_path = tmp_path / "my document.pdf"
        result = default_output_name(pdf_path)
        assert result == tmp_path / "my document_llm.txt"

    def test_pdf_with_multiple_dots(self, tmp_path: Path) -> None:
        pdf_path = tmp_path / "file.v2.pdf"
        result = default_output_name(pdf_path)
        assert result == tmp_path / "file.v2_llm.txt"

    def test_output_in_same_directory_as_pdf(self, tmp_path: Path) -> None:
        pdf_path = tmp_path / "subdir" / "book.pdf"
        result = default_output_name(pdf_path)
        assert result.parent == pdf_path.parent

    def test_output_has_txt_extension(self, tmp_path: Path) -> None:
        pdf_path = tmp_path / "report.pdf"
        result = default_output_name(pdf_path)
        assert result.suffix == ".txt"

    def test_output_contains_llm_suffix(self, tmp_path: Path) -> None:
        pdf_path = tmp_path / "thesis.pdf"
        result = default_output_name(pdf_path)
        assert result.stem == "thesis_llm"


class TestWriteSingle:
    """Tests for write_single function."""

    def test_writes_content_to_file(self, tmp_path: Path) -> None:
        output_path = tmp_path / "output.txt"
        write_single("Hello, world!", output_path)
        assert output_path.read_text(encoding="utf-8") == "Hello, world!"

    def test_creates_intermediate_directories(self, tmp_path: Path) -> None:
        output_path = tmp_path / "a" / "b" / "c" / "output.txt"
        write_single("nested content", output_path)
        assert output_path.exists()
        assert output_path.read_text(encoding="utf-8") == "nested content"

    def test_overwrites_existing_file(self, tmp_path: Path) -> None:
        output_path = tmp_path / "output.txt"
        output_path.write_text("old content", encoding="utf-8")
        write_single("new content", output_path)
        assert output_path.read_text(encoding="utf-8") == "new content"

    def test_writes_utf8_encoding(self, tmp_path: Path) -> None:
        output_path = tmp_path / "unicode.txt"
        content = "日本語テスト — ñ — émojis 🎉"
        write_single(content, output_path)
        assert output_path.read_text(encoding="utf-8") == content

    def test_writes_empty_content(self, tmp_path: Path) -> None:
        output_path = tmp_path / "empty.txt"
        write_single("", output_path)
        assert output_path.read_text(encoding="utf-8") == ""


class TestWriteChunks:
    """Tests for write_chunks function."""

    def test_writes_single_chunk(self, tmp_path: Path) -> None:
        chunks = [Chunk(content="chunk 1 content", page_numbers=[1, 2], token_count=100)]
        base_path = tmp_path / "output.txt"
        paths = write_chunks(chunks, base_path)
        assert len(paths) == 1
        assert paths[0] == tmp_path / "output_part1.txt"
        assert paths[0].read_text(encoding="utf-8") == "chunk 1 content"

    def test_writes_multiple_chunks(self, tmp_path: Path) -> None:
        chunks = [
            Chunk(content="first chunk", page_numbers=[1, 2], token_count=50),
            Chunk(content="second chunk", page_numbers=[3, 4], token_count=60),
            Chunk(content="third chunk", page_numbers=[5], token_count=30),
        ]
        base_path = tmp_path / "output.txt"
        paths = write_chunks(chunks, base_path)
        assert len(paths) == 3
        assert paths[0] == tmp_path / "output_part1.txt"
        assert paths[1] == tmp_path / "output_part2.txt"
        assert paths[2] == tmp_path / "output_part3.txt"
        assert paths[0].read_text(encoding="utf-8") == "first chunk"
        assert paths[1].read_text(encoding="utf-8") == "second chunk"
        assert paths[2].read_text(encoding="utf-8") == "third chunk"

    def test_chunk_naming_pattern(self, tmp_path: Path) -> None:
        chunks = [
            Chunk(content=f"chunk {i}", page_numbers=[i], token_count=10)
            for i in range(1, 6)
        ]
        base_path = tmp_path / "mybook.txt"
        paths = write_chunks(chunks, base_path)
        for i, path in enumerate(paths, start=1):
            assert path.name == f"mybook_part{i}.txt"

    def test_creates_intermediate_directories(self, tmp_path: Path) -> None:
        chunks = [Chunk(content="content", page_numbers=[1], token_count=10)]
        base_path = tmp_path / "nested" / "dir" / "output.txt"
        paths = write_chunks(chunks, base_path)
        assert paths[0].exists()

    def test_overwrites_existing_chunk_files(self, tmp_path: Path) -> None:
        existing = tmp_path / "output_part1.txt"
        existing.write_text("old data", encoding="utf-8")
        chunks = [Chunk(content="new data", page_numbers=[1], token_count=10)]
        base_path = tmp_path / "output.txt"
        paths = write_chunks(chunks, base_path)
        assert paths[0].read_text(encoding="utf-8") == "new data"

    def test_returns_list_of_written_paths(self, tmp_path: Path) -> None:
        chunks = [
            Chunk(content="a", page_numbers=[1], token_count=5),
            Chunk(content="b", page_numbers=[2], token_count=5),
        ]
        base_path = tmp_path / "doc.txt"
        paths = write_chunks(chunks, base_path)
        assert all(p.exists() for p in paths)
        assert len(paths) == 2

    def test_empty_chunks_list(self, tmp_path: Path) -> None:
        base_path = tmp_path / "output.txt"
        paths = write_chunks([], base_path)
        assert paths == []
