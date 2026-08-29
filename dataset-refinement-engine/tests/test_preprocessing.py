"""
test_preprocessing.py

Tests for the preprocessing module.
Run with: python -m pytest tests/ -v
"""

import sys
import os

# Add src/ to path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from preprocessing import clean_sentence, split_into_sentences


class TestCleanSentence:
    """Tests for the clean_sentence() function."""

    def test_strips_whitespace(self):
        """Leading and trailing whitespace should be removed."""
        result = clean_sentence("  CPU is the brain of a computer.  ")
        assert result == "CPU is the brain of a computer."

    def test_collapses_multiple_spaces(self):
        """Multiple internal spaces should become a single space."""
        result = clean_sentence("CPU  performs   calculations.")
        assert result == "CPU performs calculations."

    def test_empty_string_returns_empty(self):
        """Empty string input should return empty string."""
        result = clean_sentence("")
        assert result == ""

    def test_none_like_empty_returns_empty(self):
        """Whitespace-only string should return empty string."""
        result = clean_sentence("   ")
        assert result == ""

    def test_preserves_negation_words(self):
        """Words like 'not', 'no', 'never' must not be removed."""
        result = clean_sentence("This is not a valid approach.")
        assert "not" in result

    def test_preserves_original_capitalization(self):
        """Sentence should not be lowercased by this function."""
        result = clean_sentence("Python is Easy to Learn.")
        assert result[0].isupper()


class TestSplitIntoSentences:
    """Tests for split_into_sentences() function."""

    def test_basic_split(self):
        """Each line should become one sentence."""
        content = "CPU is fast.\nRAM is temporary.\nHDD stores data."
        result = split_into_sentences(content)
        assert len(result) == 3

    def test_empty_lines_ignored(self):
        """Blank lines should not produce empty sentences."""
        content = "CPU is fast.\n\n\nRAM is temporary."
        result = split_into_sentences(content)
        assert "" not in result
        assert len(result) == 2

    def test_single_sentence(self):
        """Single line should return a list of one sentence."""
        content = "Python is a programming language."
        result = split_into_sentences(content)
        assert len(result) == 1
        assert result[0] == "Python is a programming language."

    def test_whitespace_only_lines_ignored(self):
        """Lines with only spaces should be ignored."""
        content = "CPU is fast.\n   \n   \nRAM is memory."
        result = split_into_sentences(content)
        assert len(result) == 2
