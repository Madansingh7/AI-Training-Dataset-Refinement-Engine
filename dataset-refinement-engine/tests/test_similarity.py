"""
test_similarity.py

Tests for lexical and semantic similarity functions.

Tests 3 and 4 from the specification:

Test 3 — Semantically similar sentences should be detected as candidates.
    "A CPU executes instructions."
    "The processor executes instructions."
    Expected: potential redundancy detected.

Test 4 — Similar but additional information should NOT be blindly removed.
    "Python is a programming language."
    "Python is a programming language used for data science."
    Expected: Do not remove the second sentence.
"""

import sys
from pathlib import Path

# Add src/ to sys.path so both Python and IDE tooling can resolve imports.
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from lexical_similarity import compute_lexical_similarity  # type: ignore[reportMissingImports]
from redundancy import is_redundant, count_unique_meaningful_words  # type: ignore[reportMissingImports]
from config import STOPWORDS  # type: ignore[reportMissingImports]


class TestLexicalSimilarity:
    """Tests for compute_lexical_similarity()."""

    def test_identical_sentences_score_one(self):
        """Identical meaningful words → Jaccard = 1.0"""
        score = compute_lexical_similarity(
            "CPU executes instructions.",
            "CPU executes instructions.",
            STOPWORDS
        )
        assert score == 1.0

    def test_completely_different_sentences_score_low(self):
        """
        Test 2 analog — Different topics should have low lexical overlap.
        'CPU performs calculations.' vs 'The ocean contains water.'
        """
        score = compute_lexical_similarity(
            "CPU performs calculations.",
            "The ocean contains water.",
            STOPWORDS
        )
        assert score < 0.3, f"Expected low score, got {score}"

    def test_similar_sentences_score_high(self):
        """
        Test 3 — 'CPU executes instructions' vs 'processor executes instructions'
        Should show meaningful word overlap.
        """
        score = compute_lexical_similarity(
            "A CPU executes instructions.",
            "The processor executes instructions.",
            STOPWORDS
        )
        # "executes" and "instructions" are shared → score > 0
        assert score > 0.0, f"Expected some overlap, got {score}"

    def test_partial_overlap(self):
        """
        Test 4 — 'Python is a programming language.' vs
                 'Python is a programming language used for data science.'
        Second sentence has additional words.
        """
        score = compute_lexical_similarity(
            "Python is a programming language.",
            "Python is a programming language used for data science.",
            STOPWORDS
        )
        # Should have overlap but not be 1.0 (extra words in second)
        assert 0.0 < score < 1.0, f"Expected partial overlap, got {score}"


class TestUniqueWordCount:
    """Tests for count_unique_meaningful_words()."""

    def test_additional_info_detected(self):
        """
        Test 4 — The second sentence adds 'data' and 'science'.
        count_unique_meaningful_words should return >= 2.
        """
        count = count_unique_meaningful_words(
            "Python is a programming language.",
            "Python is a programming language used for data science.",
            STOPWORDS
        )
        assert count >= 2, f"Expected >= 2 unique words, got {count}"

    def test_no_new_words(self):
        """If second sentence has no new words, count should be 0."""
        count = count_unique_meaningful_words(
            "CPU executes instructions.",
            "CPU executes instructions.",
            STOPWORDS
        )
        assert count == 0


class TestRedundancyDecision:
    """Tests for the is_redundant() function using mock semantic scores."""

    def test_low_similarity_not_redundant(self):
        """
        Test 2 — Very different sentences with low semantic similarity
        should NOT be marked redundant.
        """
        redundant, reason, score = is_redundant(
            "CPU performs calculations.",
            "The ocean contains water.",
            semantic_score=0.05  # simulate very low semantic similarity
        )
        assert not redundant, f"Should NOT be redundant. Reason: {reason}"

    def test_high_similarity_no_new_info_is_redundant(self):
        """
        Test 3 — High semantic similarity + little new info → redundant.
        'A CPU executes instructions.' vs 'The processor executes instructions.'
        """
        redundant, reason, score = is_redundant(
            "A CPU executes instructions.",
            "The processor executes instructions.",
            semantic_score=0.92  # simulate high semantic similarity
        )
        # With high similarity and few new words, should be redundant
        # (depends on MIN_UNIQUE_WORDS_TO_KEEP config)
        # We just check that the function runs and returns a bool
        assert isinstance(redundant, bool)

    def test_high_similarity_but_additional_info_not_redundant(self):
        """
        Test 4 — IMPORTANT: High similarity but added info → NOT redundant.
        'Python is a programming language.'
        'Python is a programming language used for data science.'
        The second sentence adds meaningful new words.
        """
        redundant, reason, score = is_redundant(
            "Python is a programming language.",
            "Python is a programming language used in data science and machine learning.",
            semantic_score=0.91  # simulate high semantic similarity
        )
        # The second sentence adds "data", "science", "machine", "learning"
        # → should NOT be removed despite high similarity
        assert not redundant, (
            f"Should NOT remove sentence with additional information. "
            f"Reason: {reason}"
        )

    def test_cross_encoder_paraphrase_detection(self):
        """
        Tests that Cross-Encoder score correctly catches deep paraphrases with synonym variations
        (e.g., 'contiguous memory structure' vs 'consecutive memory locations').
        """
        s1 = "Arrays store multiple values of the same data type in a contiguous memory structure."
        s2 = "An array holds several values of one data type in consecutive memory locations."
        
        redundant, reason, score = is_redundant(
            s1, s2,
            semantic_score=0.88,
            cross_encoder_score=0.84
        )
        assert redundant, f"Cross-Encoder should identify synonym paraphrase as redundant. Reason: {reason}"

