"""
test_exact_deduplication.py

Tests for the exact duplicate removal module.
"""

import sys
import os

# Add src/ to sys.path so IDE (VS Code / PyCharm) and Python can resolve imports cleanly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from exact_deduplication import remove_exact_duplicates


class TestRemoveExactDuplicates:
    """Tests for remove_exact_duplicates()."""

    def test_basic_duplicate_removed(self):
        """
        Test 1 — Exact duplicate removal.
        Input: ["A", "A"]
        Expected: ["A"]
        """
        sentences = ["A", "A"]
        result, stats = remove_exact_duplicates(sentences)
        assert result == ["A"]
        assert stats["exact_duplicates_removed"] == 1

    def test_no_duplicates_unchanged(self):
        """
        Test 2 — Completely different sentences should both be kept.
        Input: ["CPU performs calculations.", "The ocean contains water."]
        Expected: Both sentences retained.
        """
        sentences = [
            "CPU performs calculations.",
            "The ocean contains water."
        ]
        result, stats = remove_exact_duplicates(sentences)
        assert len(result) == 2
        assert stats["exact_duplicates_removed"] == 0

    def test_multiple_duplicates(self):
        """Multiple copies of same sentence → only one kept."""
        sentences = ["Python is great.", "Python is great.", "Python is great."]
        result, stats = remove_exact_duplicates(sentences)
        assert len(result) == 1
        assert stats["exact_duplicates_removed"] == 2

    def test_mixed_unique_and_duplicate(self):
        """Mix of unique and duplicate sentences."""
        sentences = [
            "CPU is fast.",
            "RAM is memory.",
            "CPU is fast.",   # duplicate
            "GPU handles graphics."
        ]
        result, stats = remove_exact_duplicates(sentences)
        assert len(result) == 3
        assert stats["exact_duplicates_removed"] == 1

    def test_preserves_order(self):
        """The first occurrence of each sentence should be kept."""
        sentences = ["A", "B", "A", "C"]
        result, stats = remove_exact_duplicates(sentences)
        assert result == ["A", "B", "C"]

    def test_empty_list(self):
        """Empty input should return empty output."""
        sentences = []
        result, stats = remove_exact_duplicates(sentences)
        assert result == []
        assert stats["exact_duplicates_removed"] == 0

    def test_case_sensitive(self):
        """'cpu' and 'CPU' are different strings (case-sensitive)."""
        sentences = ["cpu is fast.", "CPU is fast."]
        result, stats = remove_exact_duplicates(sentences)
        assert len(result) == 2  # Both kept — different strings

    def test_stats_are_accurate(self):
        """Stats dict must reflect actual counts."""
        sentences = ["A", "B", "A", "B", "C"]
        result, stats = remove_exact_duplicates(sentences)
        assert stats["original_count"] == 5
        assert stats["exact_duplicates_removed"] == 2
        assert stats["remaining_count"] == 3
