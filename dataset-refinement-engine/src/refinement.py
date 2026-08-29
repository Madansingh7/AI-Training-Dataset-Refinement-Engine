"""
refinement.py

This module contains the core dataset refinement pipeline. It orchestrates the
deduplication stages:
1. Preprocessing (handled prior to calling this script).
2. Candidate Generation (using fast TF-IDF lexical filtering).
3. Strong Semantic Embedding Retrieval (using dense Bi-Encoder embedding cosine similarity).
4. Cross-Encoder Paraphrase Evaluation (evaluating candidate pairs in batches).
5. Calibrated Thresholding (applying the optimal Cross-Encoder threshold).
6. Duplicate/Not-Duplicate Classification and representative selection.
"""

from config import (
    TFIDF_CANDIDATE_THRESHOLD,
    EMBEDDING_CANDIDATE_THRESHOLD,
    STOPWORDS,
    USE_CROSS_ENCODER,
    CROSS_ENCODER_MODEL_NAME,
    DEFAULT_CROSS_ENCODER_THRESHOLD
)
from lexical_similarity import get_candidate_pairs
from semantic_similarity import (
    compute_semantic_similarity,
    load_cross_encoder_model,
    compute_cross_encoder_scores_batch
)
from redundancy import is_redundant, choose_representative


# ============================================================
# Function: refine_dataset
#
# Purpose:
#     Executes the full semantic deduplication pipeline on the dataset using a
#     calibrated Cross-Encoder classifier.
#
# Input:
#     sentences               - List of strings. Preprocessed unique sentences.
#     tfidf_mat               - Sparse matrix of shape (n_sentences, n_vocab).
#     embeddings              - NumPy array of shape (n_sentences, embedding_dim).
#     cross_encoder_model     - Loaded Cross-Encoder model (optional).
#     cross_encoder_threshold - Float. Calibrated threshold for duplicate classification.
#
# Output:
#     A tuple: (refined_sentences, removed_records)
#       - refined_sentences: List of strings, the deduplicated dataset.
#       - removed_records: List of dicts, detailed diagnostic log of removed sentences.
#
# Algorithm:
#     1. Candidate Generation: Run get_candidate_pairs on the TF-IDF matrix with a low
#        lexical threshold (TFIDF_CANDIDATE_THRESHOLD) to find candidate pairs.
#     2. Strong Semantic Embedding Retrieval: For each candidate pair, compute the Bi-Encoder
#        embedding cosine similarity. Filter pairs, keeping only those where
#        embedding_similarity >= EMBEDDING_CANDIDATE_THRESHOLD.
#     3. Cross-Encoder Paraphrase Evaluation: Batch-evaluate only these filtered pairs using
#        the Cross-Encoder model.
#     4. Calibrated Thresholding & Classification: Loop over candidates in order of their
#        embeddings and evaluate redundancy using is_redundant. If classified as a duplicate:
#        - Choose a representative using choose_representative.
#        - Mark the duplicate sentence as removed, ensuring we skip it in subsequent checks.
#
# Computational Complexity:
#     Time: O(N_vocab * N_s + P_tfidf * D + P_embed * L^2)
#           where N_s is the number of sentences, P_tfidf is the number of TF-IDF candidate pairs,
#           D is the embedding dimension (384), P_embed is the number of pairs passing the Bi-Encoder
#           filter (P_embed << P_tfidf), and L is the average sentence length.
#           - TF-IDF Candidate Retrieval: O(N_s^2) but optimized via sparse matrix multiplication.
#           - Embedding cosine similarity: O(P_tfidf * D)
#           - Cross-Encoder batch inference: O(P_embed * L^2) (highly optimized via GPU/CPU batches).
#     Space: O(N_s * D + P_tfidf) to store embeddings and candidate pairs.
# ============================================================
def refine_dataset(
    sentences,
    tfidf_mat,
    embeddings,
    cross_encoder_model=None,
    cross_encoder_threshold=DEFAULT_CROSS_ENCODER_THRESHOLD
):
    # Ensure we use correct default threshold if not provided
    if cross_encoder_threshold is None:
        cross_encoder_threshold = DEFAULT_CROSS_ENCODER_THRESHOLD

    print(f"  [Stage 1] Candidate Generation using TF-IDF (threshold={TFIDF_CANDIDATE_THRESHOLD})...")
    candidate_pairs = get_candidate_pairs(tfidf_mat, TFIDF_CANDIDATE_THRESHOLD)
    print(f"            Found {len(candidate_pairs)} lexical candidate pairs.")

    if USE_CROSS_ENCODER and cross_encoder_model is None:
        print(f"            Loading Cross-Encoder model ({CROSS_ENCODER_MODEL_NAME})...")
        try:
            cross_encoder_model = load_cross_encoder_model(CROSS_ENCODER_MODEL_NAME)
        except Exception as e:
            print(f"            Warning: Could not load Cross-Encoder model ({e}). Falling back to Bi-Encoder.")
            cross_encoder_model = None

    # Step 2: Strong Semantic Embedding Retrieval (Filter candidate pairs by Bi-Encoder similarity)
    print(f"  [Stage 2] Strong Semantic Embedding Retrieval (threshold={EMBEDDING_CANDIDATE_THRESHOLD})...")
    semantic_candidates = []
    pairs_to_cross_encode = []

    # Keep track of updated representatives as we traverse
    representative = {i: sentences[i] for i in range(len(sentences))}

    for (i, j, tfidf_score) in candidate_pairs:
        # Retrieve the embeddings and calculate cosine similarity
        embedding_score = compute_semantic_similarity(embeddings[i], embeddings[j])

        # If semantic embedding score is high enough, we keep it as a candidate for Cross-Encoder
        if embedding_score >= EMBEDDING_CANDIDATE_THRESHOLD:
            semantic_candidates.append({
                "i": i,
                "j": j,
                "tfidf_score": tfidf_score,
                "embedding_score": embedding_score,
                "sent_i": representative[i],
                "sent_j": representative[j],
                "cross_encoder_score": None  # to be filled
            })
            pairs_to_cross_encode.append((sentences[i], sentences[j]))

    print(f"            Filtered down to {len(semantic_candidates)} candidate pairs for Cross-Encoder evaluation.")

    # Step 3: Cross-Encoder Paraphrase Evaluation (Batch compute)
    if cross_encoder_model is not None and pairs_to_cross_encode:
        print(f"  [Stage 3] Cross-Encoder Paraphrase Evaluation in parallel batches...")
        ce_scores_list = compute_cross_encoder_scores_batch(
            cross_encoder_model, pairs_to_cross_encode, batch_size=64
        )
        # Map scores back to semantic candidate records
        for idx, score in enumerate(ce_scores_list):
            semantic_candidates[idx]["cross_encoder_score"] = score
    elif cross_encoder_model is not None:
        print("  [Stage 3] No candidate pairs required Cross-Encoder evaluation.")

    # Step 4: Calibrated Thresholding & Duplicate/Not-Duplicate Classification
    print(f"  [Stage 4] Duplicate Classification & Selection (threshold={cross_encoder_threshold:.4f})...")
    removed_indices = set()
    removed_records = []

    for candidate in semantic_candidates:
        i = candidate["i"]
        j = candidate["j"]

        # Skip if either sentence has already been removed in this run
        if i in removed_indices or j in removed_indices:
            continue

        sent_i = representative[i]
        sent_j = representative[j]
        tfidf_score = candidate["tfidf_score"]
        embedding_score = candidate["embedding_score"]
        ce_score = candidate["cross_encoder_score"]

        # Evaluate duplicate status using the redundancy module
        is_dup, reason, decision_score = is_redundant(
            sent_i,
            sent_j,
            semantic_score=embedding_score,
            cross_encoder_score=ce_score,
            threshold=cross_encoder_threshold
        )

        if is_dup:
            # Select the most informative representative to keep
            best_sentence = choose_representative(sent_i, sent_j, STOPWORDS)

            if best_sentence == sent_i:
                removed_indices.add(j)
                removed_sentence = sent_j
                kept_sentence = sent_i
            else:
                removed_indices.add(i)
                # Update mapping so future references point to the selected representative
                representative[j] = sent_j
                removed_sentence = sent_i
                kept_sentence = sent_j

            removed_records.append({
                "removed": removed_sentence,
                "kept": kept_sentence,
                "semantic_score": round(embedding_score, 4),
                "cross_encoder_score": round(ce_score, 4) if ce_score is not None else None,
                "tfidf_score": round(tfidf_score, 4),
                "redundancy_score": round(decision_score, 4),
                "reason": reason
            })

    # Build final list of remaining sentences
    refined_sentences = [
        sentences[i]
        for i in range(len(sentences))
        if i not in removed_indices
    ]

    print(f"  Deduplication complete. Removed {len(removed_indices)} duplicates. Remaining: {len(refined_sentences)}")
    return refined_sentences, removed_records
