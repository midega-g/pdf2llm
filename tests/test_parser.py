"""Tests for page range parser."""

import pytest

from pdf2llm.exceptions import PageRangeError
from pdf2llm.parser import format_page_range, parse_page_range


class TestParsePageRange:
    """Test parse_page_range function."""

    def test_single_page(self):
        assert parse_page_range("5", 10) == [5]

    def test_single_range(self):
        assert parse_page_range("1-5", 10) == [1, 2, 3, 4, 5]

    def test_mixed_ranges_and_pages(self):
        assert parse_page_range("1-3,5,8-10", 10) == [1, 2, 3, 5, 8, 9, 10]

    def test_overlapping_ranges_deduplicated(self):
        assert parse_page_range("1-5,3-7", 10) == [1, 2, 3, 4, 5, 6, 7]

    def test_duplicate_pages_deduplicated(self):
        assert parse_page_range("3,3,3", 10) == [3]

    def test_unsorted_input_produces_sorted_output(self):
        assert parse_page_range("10,1,5", 10) == [1, 5, 10]

    def test_spaces_in_range_string(self):
        assert parse_page_range("1 - 3, 5, 8 - 10", 10) == [1, 2, 3, 5, 8, 9, 10]

    def test_single_page_equals_total(self):
        assert parse_page_range("10", 10) == [10]

    def test_range_at_boundary(self):
        assert parse_page_range("1-10", 10) == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

    # Error cases
    def test_empty_string_raises_error(self):
        with pytest.raises(PageRangeError):
            parse_page_range("", 10)

    def test_page_zero_raises_error(self):
        with pytest.raises(PageRangeError):
            parse_page_range("0", 10)

    def test_page_exceeds_total_raises_error(self):
        with pytest.raises(PageRangeError, match="out of range"):
            parse_page_range("11", 10)

    def test_range_exceeds_total_raises_error(self):
        with pytest.raises(PageRangeError, match="out of range"):
            parse_page_range("5-15", 10)

    def test_inverted_range_raises_error(self):
        with pytest.raises(PageRangeError, match="greater than end"):
            parse_page_range("10-5", 10)

    def test_non_numeric_input_raises_error(self):
        with pytest.raises(PageRangeError):
            parse_page_range("abc", 10)

    def test_invalid_syntax_raises_error(self):
        with pytest.raises(PageRangeError):
            parse_page_range("1--5", 10)

    def test_trailing_comma_raises_error(self):
        with pytest.raises(PageRangeError):
            parse_page_range("1,2,", 10)


class TestFormatPageRange:
    """Test format_page_range function."""

    def test_empty_list(self):
        assert format_page_range([]) == ""

    def test_single_page(self):
        assert format_page_range([5]) == "5"

    def test_consecutive_pages_compacted(self):
        assert format_page_range([1, 2, 3]) == "1-3"

    def test_non_consecutive_pages(self):
        assert format_page_range([1, 3, 5]) == "1, 3, 5"

    def test_mixed_ranges_and_singles(self):
        assert format_page_range([1, 2, 3, 5]) == "1-3, 5"

    def test_multiple_ranges(self):
        assert format_page_range([1, 2, 3, 5, 6, 7, 10]) == "1-3, 5-7, 10"

    def test_all_pages(self):
        assert format_page_range([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) == "1-10"

    def test_two_element_range(self):
        assert format_page_range([1, 2]) == "1-2"

    def test_handles_unsorted_input(self):
        assert format_page_range([5, 1, 3, 2]) == "1-3, 5"

    def test_handles_duplicates(self):
        assert format_page_range([1, 1, 2, 2, 3]) == "1-3"


class TestRoundTrip:
    """Test that parse → format → parse produces the same result."""

    def test_round_trip_simple_range(self):
        pages = parse_page_range("1-5", 10)
        formatted = format_page_range(pages)
        reparsed = parse_page_range(formatted, 10)
        assert pages == reparsed

    def test_round_trip_mixed(self):
        pages = parse_page_range("1-3,5,8-10", 10)
        formatted = format_page_range(pages)
        reparsed = parse_page_range(formatted, 10)
        assert pages == reparsed

    def test_round_trip_single_page(self):
        pages = parse_page_range("7", 10)
        formatted = format_page_range(pages)
        reparsed = parse_page_range(formatted, 10)
        assert pages == reparsed
