"""
lexical_similarity.py

Computes TF-IDF based cosine similarity between sentences.
Used as a fast pre-filter before the more expensive semantic step.

TF-IDF stands for Term Frequency - Inverse Document Frequency.
It measures how important a word is to a sentence relative to
all other sentences in the dataset.

Cosine similarity measures how "close" two vectors are in
direction, regardless of their length. 1.0 = identical, 0.0 = no overlap.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


# ============================================================
# Function: build_tfidf_matrix
#
# Purpose:
#     Converts a list of sentences into a TF-IDF matrix.
#     Each row in the matrix is one sentence represented
#     as a numerical vector.
#
# Input:
#     sentences - List of sentence strings.
#
# Output:
#     A tuple: (tfidf_matrix, vectorizer)
#       - tfidf_matrix: sparse matrix of shape (n_sentences, n_vocab)
#       - vectorizer: the fitted TfidfVectorizer (needed to transform
#                     new sentences using the same vocabulary)
#
# How it works:
#     scikit-learn's TfidfVectorizer:
#       1. Builds a vocabulary from all sentences.
#       2. For each sentence, calculates TF-IDF scores for each word.
#       3. Returns a matrix where each row = one sentence.
#
# Why it exists:
#     TF-IDF similarity is very fast to compute and gives a good
#     first approximation of sentence similarity based on shared words.
# ============================================================
def build_tfidf_matrix(sentences):
    vectorizer = TfidfVectorizer(
        lowercase=True,     # Normalize case for comparison
        stop_words='english' # Remove common English words like "the", "is"
    )
    tfidf_matrix = vectorizer.fit_transform(sentences)
    return tfidf_matrix, vectorizer


# ============================================================
# Function: get_candidate_pairs
#
# Purpose:
#     Finds pairs of sentences whose TF-IDF cosine similarity
#     is above the given threshold. These are candidates for
#     deeper semantic comparison.
#
# Input:
#     tfidf_matrix - The TF-IDF matrix from build_tfidf_matrix().
#     threshold    - Float. Pairs with similarity >= threshold are returned.
#
# Output:
#     A list of tuples: [(i, j, score), ...]
#       - i, j: sentence indices (i < j always, no duplicates)
#       - score: TF-IDF cosine similarity between sentence i and j
#
# How it works:
#     Computes the full cosine similarity matrix between all pairs.
#     Then extracts only the upper triangle (i < j) above threshold.
#     This avoids comparing a sentence to itself and avoids duplicates.
#
# Why it exists:
#     Instead of running expensive embedding comparisons on ALL pairs
#     (which is O(n^2)), we use TF-IDF to quickly filter down to
#     only "potentially similar" pairs. This saves a lot of time.
#
# Edge cases:
#     If no pairs are above threshold, returns an empty list.
# ============================================================
def get_candidate_pairs(tfidf_matrix, threshold):
    # Compute cosine similarity between all sentence pairs
    # sim_matrix[i][j] = similarity between sentence i and sentence j
    sim_matrix = cosine_similarity(tfidf_matrix)

    candidate_pairs = []
    n = sim_matrix.shape[0]

    for i in range(n):
        for j in range(i + 1, n):  # Only upper triangle (i < j)
            score = sim_matrix[i][j]
            if score >= threshold:
                candidate_pairs.append((i, j, float(score)))

    return candidate_pairs


# ============================================================
# Function: compute_lexical_similarity
#
# Purpose:
#     Computes the lexical (word-overlap) similarity between
#     two individual sentences using Jaccard similarity.
#
# Input:
#     sentence_a - String. First sentence.
#     sentence_b - String. Second sentence.
#     stopwords  - Set of words to ignore during comparison.
#
# Output:
#     A float between 0.0 and 1.0.
#       1.0 = identical meaningful words
#       0.0 = no shared meaningful words
#
# How it works:
#     Jaccard similarity = |intersection| / |union|
#     Applied to the set of meaningful (non-stopword) words.
#
# Why it exists:
#     Provides a simple word-overlap score used as part of the
#     final redundancy score alongside semantic similarity.
# ============================================================
def compute_lexical_similarity(sentence_a, sentence_b, stopwords):
    # Split into individual words and lowercase
    words_a = set(w.lower() for w in sentence_a.split() if w.lower() not in stopwords)
    words_b = set(w.lower() for w in sentence_b.split() if w.lower() not in stopwords)

    intersection = words_a & words_b  # Words in both
    union = words_a | words_b         # Words in either

    if not union:
        return 0.0  # Avoid division by zero if union is empty

    return len(intersection) / len(union)

