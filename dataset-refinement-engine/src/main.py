"""
main.py

Entry point for the AI Training Dataset Refinement Engine.

Run with:
    python src/main.py

This script coordinates the full pipeline:
    1. Read and preprocess the raw dataset
    2. Remove exact duplicates
    3. Build TF-IDF matrix
    4. Generate sentence embeddings
    5. Detect semantic redundancy
    6. Generate all output files
"""

import sys
import os

# Make sure src/ is on the Python path when running from project root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    INPUT_FILE,
    OUTPUT_DIR,
    REFINED_FILE,
    REPORT_JSON_FILE,
    REPORT_TXT_FILE,
    REMOVED_FILE,
    EMBEDDING_MODEL_NAME,
    USE_CROSS_ENCODER,
    CROSS_ENCODER_MODEL_NAME
)
from preprocessing import preprocess
from exact_deduplication import remove_exact_duplicates
from lexical_similarity import build_tfidf_matrix
from embeddings import load_embedding_model, generate_embeddings
from refinement import refine_dataset
from semantic_similarity import load_cross_encoder_model
from calibration import calibrate_thresholds, print_calibration_report

from reporting import (
    ensure_output_dir,
    save_refined_dataset,
    save_report_json,
    save_refinement_report_txt,
    save_removed_sentences,
    compute_stats
)


def print_header(title):
    """Print a formatted section header."""
    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)


def print_step(step_number, description):
    """Print a step indicator."""
    print(f"\n[Step {step_number}] {description}")
    print("-" * 40)


def main():
    print_header("AI DATASET REFINEMENT ENGINE")
    print("Version 1.0 — Non-LLM Extractive Refinement")
    print(f"Input : {INPUT_FILE}")
    print(f"Output: {OUTPUT_DIR}")

    # --------------------------------------------------
    # STEP 1: Read and preprocess the dataset
    # --------------------------------------------------
    print_step(1, "Reading and preprocessing dataset...")
    sentences = preprocess(INPUT_FILE)
    original_count = len(sentences)
    print(f"  Total sentences loaded: {original_count}")

    # --------------------------------------------------
    # STEP 2: Remove exact duplicates
    # --------------------------------------------------
    print_step(2, "Removing exact duplicates...")
    unique_sentences, exact_stats = remove_exact_duplicates(sentences)
    exact_dupes_removed = exact_stats["exact_duplicates_removed"]
    print(f"  Exact duplicates removed : {exact_dupes_removed}")
    print(f"  Sentences remaining      : {len(unique_sentences)}")

    # --------------------------------------------------
    # STEP 3: Build TF-IDF matrix for candidate filtering
    # --------------------------------------------------
    print_step(3, "Building TF-IDF matrix...")
    tfidf_matrix, vectorizer = build_tfidf_matrix(unique_sentences)
    print(f"  TF-IDF matrix shape: {tfidf_matrix.shape}")

    # --------------------------------------------------
    # STEP 4: Generate sentence embeddings
    # --------------------------------------------------
    print_step(4, "Generating sentence embeddings...")
    model = load_embedding_model(EMBEDDING_MODEL_NAME)
    embeddings = generate_embeddings(model, unique_sentences)

    # --------------------------------------------------
    # STEP 4.5: Calibrate Cross-Encoder threshold
    # --------------------------------------------------
    cross_encoder_model = None
    calibrated_threshold = None
    if USE_CROSS_ENCODER:
        print_step("4.5", "Calibrating Cross-Encoder threshold...")
        try:
            print(f"  Loading Cross-Encoder model: {CROSS_ENCODER_MODEL_NAME}...")
            cross_encoder_model = load_cross_encoder_model(CROSS_ENCODER_MODEL_NAME)
            print("  Running threshold calibration on validation pairs...")
            calibration_results = calibrate_thresholds(model, cross_encoder_model)
            print_calibration_report(calibration_results)
            calibrated_threshold = calibration_results["optimal_threshold"]
            print(f"  Dynamic Optimal Cross-Encoder Threshold: {calibrated_threshold:.4f}")
        except Exception as e:
            print(f"  Warning: Calibration failed ({e}). Using default fallback.")
            calibrated_threshold = None

    # --------------------------------------------------
    # STEP 5: Run semantic refinement
    # --------------------------------------------------
    print_step(5, "Running semantic redundancy detection...")
    refined_sentences, removed_records = refine_dataset(
        unique_sentences,
        tfidf_matrix,
        embeddings,
        cross_encoder_model=cross_encoder_model,
        cross_encoder_threshold=calibrated_threshold
    )
    semantic_dupes_removed = len(removed_records)
    final_count = len(refined_sentences)

    # --------------------------------------------------
    # STEP 6: Save all output files
    # --------------------------------------------------
    print_step(6, "Saving output files...")
    ensure_output_dir(OUTPUT_DIR)

    # Compute statistics
    stats = compute_stats(
        original_count=original_count,
        exact_dupes=exact_dupes_removed,
        semantic_dupes=semantic_dupes_removed,
        final_count=final_count
    )

    save_refined_dataset(refined_sentences, REFINED_FILE)
    save_report_json(stats, REPORT_JSON_FILE)
    save_refinement_report_txt(stats, REPORT_TXT_FILE)
    save_removed_sentences(removed_records, REMOVED_FILE)

    # --------------------------------------------------
    # FINAL SUMMARY
    # --------------------------------------------------
    print_header("REFINEMENT COMPLETE")
    print(f"Original sentences  : {original_count}")
    print(f"Exact dupes removed : {exact_dupes_removed}")
    print(f"Semantic dupes removed: {semantic_dupes_removed}")
    print(f"Final sentences     : {final_count}")
    print(f"Reduction           : {stats['reduction_percentage']:.1f}%")
    print()
    print("Output files:")
    print(f"  {REFINED_FILE}")
    print(f"  {REPORT_JSON_FILE}")
    print(f"  {REPORT_TXT_FILE}")
    print(f"  {REMOVED_FILE}")
    print()


if __name__ == "__main__":
    main()
