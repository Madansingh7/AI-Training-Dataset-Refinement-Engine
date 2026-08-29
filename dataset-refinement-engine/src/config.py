# ============================================================
# File: config.py
#
# Purpose:
#     Central configuration for the AI Dataset Refinement Engine.
#     All important parameters are stored here so they can be
#     easily changed without touching the main algorithm code.
#
# How to use:
#     Import this file in any module:
#         from config import SEMANTIC_SIMILARITY_THRESHOLD
#
# Note:
#     These values are experimental starting points.
#     They may need tuning depending on your dataset.
# ============================================================

import os

# -------------------------------------------------------
# FILE PATHS
# -------------------------------------------------------

# Root of the project (one level above src/)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Input dataset path
INPUT_FILE = os.path.join(PROJECT_ROOT, "data", "raw", "computer_science_1000.txt")

# Output directory
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "output")

# Output file paths
REFINED_FILE          = os.path.join(OUTPUT_DIR, "refined.txt")
REPORT_JSON_FILE      = os.path.join(OUTPUT_DIR, "report.json")
REPORT_TXT_FILE       = os.path.join(OUTPUT_DIR, "refinement_report.txt")
REMOVED_FILE          = os.path.join(OUTPUT_DIR, "removed_sentences.txt")

# -------------------------------------------------------
# SIMILARITY THRESHOLDS
#
# These control how aggressively the system removes sentences.
#
# Higher values = less aggressive (fewer sentences removed).
# Lower values  = more aggressive (more sentences removed).
#
# IMPORTANT: These are experimental values, not scientifically
# optimal. Tune them based on your dataset and requirements.
# -------------------------------------------------------

# TF-IDF cosine similarity threshold.
# Coarse candidate generation pre-filter.
TFIDF_CANDIDATE_THRESHOLD = 0.10

# Strong semantic embedding (Bi-Encoder) similarity threshold.
# Pairs with embedding cosine similarity >= this are retrieved as candidates
# for evaluation by the expensive Cross-Encoder.
EMBEDDING_CANDIDATE_THRESHOLD = 0.55

# Default Cross-Encoder duplicate threshold (fallback if calibration is skipped).
# Calibrated to 0.36 on our CS paraphrase/hard-negative calibration dataset.
DEFAULT_CROSS_ENCODER_THRESHOLD = 0.36

# Semantic (embedding) similarity threshold (fallback / baseline).
SEMANTIC_SIMILARITY_THRESHOLD = 0.80

# Lexical (word overlap) similarity threshold.
LEXICAL_SIMILARITY_THRESHOLD = 0.70

# -------------------------------------------------------
# REDUNDANCY SCORE WEIGHTS
# -------------------------------------------------------

SEMANTIC_WEIGHT = 0.70
LEXICAL_WEIGHT  = 0.30

# Final threshold: fallback if Cross-Encoder is disabled.
REDUNDANCY_SCORE_THRESHOLD = 0.80

# -------------------------------------------------------
# INFORMATION RETENTION SETTINGS
# -------------------------------------------------------

# A sentence must add at least this many unique meaningful words
# to be considered "informative enough" to keep.
MIN_UNIQUE_WORDS_TO_KEEP = 3

# Minimum sentence length (in words) to be considered for
# representative selection. Very short sentences are deprioritized.
MIN_SENTENCE_LENGTH_WORDS = 5

# -------------------------------------------------------
# EMBEDDING MODEL
# -------------------------------------------------------

# Pretrained model from sentence-transformers library.
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

# -------------------------------------------------------
# CROSS-ENCODER (PARAPHRASE RE-RANKER) MODEL
# -------------------------------------------------------

# Enables Cross-Encoder token-level pair evaluation for deep paraphrases
USE_CROSS_ENCODER = True
CROSS_ENCODER_MODEL_NAME = "cross-encoder/stsb-distilroberta-base"
CROSS_ENCODER_THRESHOLD = 0.36

# Metric used for threshold calibration:
# - "f1"  : Standard F1-score (balances precision and recall equally).
# - "f0.5": Precision-focused F0.5-score (weights precision twice as heavily as recall).
#           Highly recommended for dataset refinement, as removing non-duplicate sentences
#           (False Positives) is far worse than leaving some duplicates (False Negatives).
CALIBRATION_METRIC = "f0.5"




# -------------------------------------------------------
# STOPWORDS (basic English stopwords for lexical comparison)
#
# These words are excluded when comparing meaningful content.
# NOTE: Words like "not", "no", "never" are intentionally
# kept to preserve sentence meaning.
# -------------------------------------------------------

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will",
    "would", "could", "should", "may", "might", "shall", "can",
    "to", "of", "in", "on", "at", "for", "with", "by", "from",
    "up", "about", "into", "through", "during", "before", "after",
    "above", "below", "between", "out", "off", "over", "under",
    "again", "further", "then", "once", "and", "but", "or", "so",
    "if", "as", "it", "its", "this", "that", "these", "those",
    "which", "who", "whom", "what", "when", "where", "how", "all",
    "both", "each", "few", "more", "most", "other", "some", "such",
    "than", "too", "very", "just", "because", "while", "also",
    "they", "them", "their", "we", "our", "you", "your", "he",
    "she", "his", "her", "i", "my", "me", "us"
}
