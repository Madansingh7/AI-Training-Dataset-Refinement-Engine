"""
redundancy.py

This module contains the logic to determine whether a sentence is redundant
given another sentence.

It implements two decision strategies:
1. Cross-Encoder Strategy (Primary):
   - Compares the Cross-Encoder score of the pair directly against the calibrated threshold.
   - Captures true semantic duplicate/paraphrase relation regardless of word choices or grammar.
2. Fallback Bi-Encoder + Lexical Strategy (Used only if Cross-Encoder is unavailable):
   - Computes a weighted sum of embedding similarity and Jaccard word-overlap similarity.
   - Applies an information check (unique words count) to prevent removing sentences that
     contain extra information.
"""

from config import (
    SEMANTIC_WEIGHT,
    LEXICAL_WEIGHT,
    REDUNDANCY_SCORE_THRESHOLD,
    MIN_UNIQUE_WORDS_TO_KEEP,
    STOPWORDS,
    CROSS_ENCODER_THRESHOLD
)
from lexical_similarity import compute_lexical_similarity


# ============================================================
# Function: compute_redundancy_score
#
# Purpose:
#     Combines semantic embedding similarity and lexical similarity
#     into a single weighted score.
#
# Input:
#     semantic_score - Float [0, 1]. Cosine similarity of sentence embeddings.
#     lexical_score  - Float [0, 1]. Jaccard overlap of non-stopword words.
#
# Output:
#     A float [0, 1] representing the combined redundancy score.
#
# Algorithm:
#     redundancy_score = (w_semantic * semantic_score) + (w_lexical * lexical_score)
#
# Computational Complexity:
#     Time: O(1) basic arithmetic operations.
#     Space: O(1) memory.
# ============================================================
def compute_redundancy_score(semantic_score, lexical_score):
    return (SEMANTIC_WEIGHT * semantic_score) + (LEXICAL_WEIGHT * lexical_score)


# ============================================================
# Function: count_unique_meaningful_words
#
# Purpose:
#     Counts the number of words in sentence_b that do not appear
#     in sentence_a and are not stopwords.
#
# Input:
#     sentence_a - String. The reference sentence.
#     sentence_b - String. The candidate sentence being evaluated.
#     stopwords  - Set of strings representing words to ignore.
#
# Output:
#     An integer representing the count of new meaningful words in sentence_b.
#
# Algorithm:
#     1. Tokenize sentences by whitespace.
#     2. Convert tokens to lowercase and filter out stopwords.
#     3. Create word sets for both sentences.
#     4. Return the size of the difference set (words in B but not in A).
#
# Computational Complexity:
#     Time: O(N + M) where N and M are the number of characters in sentences A and B.
#     Space: O(W_A + W_B) where W_A and W_B are the number of unique words.
# ============================================================
def count_unique_meaningful_words(sentence_a, sentence_b, stopwords):
    words_a = set(w.lower() for w in sentence_a.split() if w.lower() not in stopwords)
    words_b = set(w.lower() for w in sentence_b.split() if w.lower() not in stopwords)

    # Words in B that are new (not in A)
    unique_to_b = words_b - words_a
    return len(unique_to_b)


# ============================================================
# Function: choose_representative
#
# Purpose:
#     Given two sentences identified as semantic duplicates, decides which one
#     to keep in the final dataset based on informativeness.
#
# Input:
#     sentence_a - String. First sentence.
#     sentence_b - String. Second sentence.
#     stopwords  - Set of strings representing words to ignore.
#
# Output:
#     String. The selected sentence to be kept.
#
# Algorithm:
#     1. Count meaningful (non-stopword) words in both sentences.
#     2. If one has more meaningful words, keep it.
#     3. If tied, keep the one with longer string length.
#     4. If still tied, default to sentence_a to preserve order.
#
# Computational Complexity:
#     Time: O(L) where L is the sum of characters of both sentences.
#     Space: O(W) where W is the number of words in both sentences.
# ============================================================
def choose_representative(sentence_a, sentence_b, stopwords):
    # Count meaningful words in each sentence
    words_a = [w for w in sentence_a.split() if w.lower() not in stopwords]
    words_b = [w for w in sentence_b.split() if w.lower() not in stopwords]

    # Rule 1: Prefer more meaningful words
    if len(words_b) > len(words_a):
        return sentence_b
    elif len(words_a) > len(words_b):
        return sentence_a

    # Rule 2: Prefer longer sentence overall
    if len(sentence_b) > len(sentence_a):
        return sentence_b
    elif len(sentence_a) > len(sentence_b):
        return sentence_a

    # Rule 3: Default to sentence_a (preserve original order)
    return sentence_a


# ============================================================
# Function: is_redundant
#
# Purpose:
#     Determines whether sentence_b is a semantic duplicate of sentence_a.
#
# Input:
#     sentence_a          - String. Reference sentence.
#     sentence_b          - String. Candidate sentence.
#     semantic_score      - Float. Cosine similarity of sentence embeddings.
#     cross_encoder_score - Float (optional). Score from the Cross-Encoder model.
#     threshold           - Float. Decision threshold for Cross-Encoder (default from config).
#
# Output:
#     A tuple: (is_redundant_bool, reason_string, score_used_float)
#
# Algorithm:
#     If cross_encoder_score is provided:
#       - The decision is based purely on the calibrated Cross-Encoder threshold:
#         is_redundant = (cross_encoder_score >= threshold)
#         This avoids false positives from topical word overlap (e.g. "passed" vs "failed")
#         and false negatives from rewordings with low word overlap.
#     If cross_encoder_score is NOT provided (fallback):
#       - Compute lexical Jaccard similarity.
#       - Compute weighted redundancy score: w1 * semantic_score + w2 * lexical_score.
#       - Check if redundancy score >= REDUNDANCY_SCORE_THRESHOLD.
#       - If it is, verify that sentence_b does not add significant new information
#         (new unique words count < MIN_UNIQUE_WORDS_TO_KEEP).
#
# Computational Complexity:
#     Time: O(L) where L is the combined string length, due to tokenization and set operations.
#     Space: O(W) where W is the number of words.
# ============================================================
def is_redundant(sentence_a, sentence_b, semantic_score, cross_encoder_score=None, threshold=CROSS_ENCODER_THRESHOLD):
    if cross_encoder_score is not None:
        # Cross-Encoder evaluates deep token-level sentence-pair paraphrase score directly.
        # This is our primary, strict evaluator.
        is_dup = cross_encoder_score >= threshold
        if is_dup:
            reason = (
                f"Cross-Encoder score {cross_encoder_score:.4f} >= calibrated threshold {threshold:.4f}. "
                f"Confirmed semantic duplicate."
            )
        else:
            reason = (
                f"Cross-Encoder score {cross_encoder_score:.4f} < calibrated threshold {threshold:.4f}. "
                f"Sentences express different propositions/meanings."
            )
        return is_dup, reason, cross_encoder_score

    # ----------------------------------------------------
    # FALLBACK STRATEGY (Cross-Encoder unavailable)
    # ----------------------------------------------------
    # Compute lexical similarity
    lexical_score = compute_lexical_similarity(sentence_a, sentence_b, STOPWORDS)

    # Compute baseline redundancy score
    redundancy_score = compute_redundancy_score(semantic_score, lexical_score)

    # Step 1: Check if score is below threshold
    if redundancy_score < REDUNDANCY_SCORE_THRESHOLD:
        reason = (
            f"Fallback redundancy score {redundancy_score:.2f} < threshold "
            f"{REDUNDANCY_SCORE_THRESHOLD}. Sentence is not redundant."
        )
        return False, reason, redundancy_score

    # Step 2: Information check — check for new info
    unique_word_count = count_unique_meaningful_words(sentence_a, sentence_b, STOPWORDS)

    if unique_word_count >= MIN_UNIQUE_WORDS_TO_KEEP:
        reason = (
            f"Fallback redundancy score is high ({redundancy_score:.2f}) but candidate sentence adds "
            f"{unique_word_count} new unique words. Keeping for additional information."
        )
        return False, reason, redundancy_score

    # Step 3: Confirmed redundant under fallback
    reason = (
        f"Fallback semantic similarity ({semantic_score:.2f}), "
        f"lexical overlap ({lexical_score:.2f}), redundancy score ({redundancy_score:.2f}) >= "
        f"{REDUNDANCY_SCORE_THRESHOLD}. Redundant."
    )
    return True, reason, redundancy_score
