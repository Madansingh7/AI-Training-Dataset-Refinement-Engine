"""
reporting.py

Generates all output files from the refinement results:
  1. refined.txt         - The cleaned dataset
  2. report.json         - Machine-readable statistics
  3. refinement_report.txt - Human-readable summary
  4. removed_sentences.txt - Details of each removed sentence
"""

import json
import os


# ============================================================
# Function: ensure_output_dir
#
# Purpose:
#     Creates the output directory if it does not exist.
#
# Input:
#     output_dir - String path to the output directory.
#
# Output:
#     None. Creates directory on disk if missing.
#
# Why it exists:
#     Prevents file write errors when the output directory
#     does not yet exist.
# ============================================================
def ensure_output_dir(output_dir):
    os.makedirs(output_dir, exist_ok=True)


# ============================================================
# Function: save_refined_dataset
#
# Purpose:
#     Writes the final list of refined sentences to a .txt file.
#     One sentence per line.
#
# Input:
#     refined_sentences - List of sentence strings to keep.
#     filepath          - Output file path string.
#
# Output:
#     None. Writes file to disk.
#
# Why it exists:
#     The refined dataset is the primary deliverable.
# ============================================================
def save_refined_dataset(refined_sentences, filepath):
    with open(filepath, "w", encoding="utf-8") as f:
        for sentence in refined_sentences:
            f.write(sentence + "\n")
    print(f"  Refined dataset saved: {filepath}")


# ============================================================
# Function: save_report_json
#
# Purpose:
#     Saves a machine-readable JSON summary of the refinement results.
#
# Input:
#     stats    - Dict containing all statistics.
#     filepath - Output file path string.
#
# Output:
#     None. Writes JSON file to disk.
#
# Why it exists:
#     JSON format makes the statistics easy to parse programmatically,
#     useful for dashboards or automated testing.
#
# IMPORTANT:
#     All values are computed from the actual run.
#     No values are hardcoded.
# ============================================================
def save_report_json(stats, filepath):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=4)
    print(f"  JSON report saved: {filepath}")


# ============================================================
# Function: save_refinement_report_txt
#
# Purpose:
#     Saves a human-readable plain-text report.
#
# Input:
#     stats    - Dict containing all statistics.
#     filepath - Output file path string.
#
# Output:
#     None. Writes report file to disk.
#
# Why it exists:
#     A plain-text report is easy to read without any tools.
#     Useful for quick inspection and sharing.
# ============================================================
def save_refinement_report_txt(stats, filepath):
    # Compute information retention estimate
    # This is an APPROXIMATE metric based on sentence count ratio.
    # It does not guarantee actual semantic information is preserved.
    if stats["original_sentences"] > 0:
        retention_pct = (stats["final_sentences"] / stats["original_sentences"]) * 100
    else:
        retention_pct = 0.0

    lines = [
        "=" * 50,
        "AI TRAINING DATASET REFINEMENT REPORT",
        "=" * 50,
        "",
        f"Original sentences:",
        f"  {stats['original_sentences']}",
        "",
        f"Exact duplicates removed:",
        f"  {stats['exact_duplicates_removed']}",
        "",
        f"Semantically redundant sentences removed:",
        f"  {stats['semantic_duplicates_removed']}",
        "",
        f"Final sentences:",
        f"  {stats['final_sentences']}",
        "",
        f"Dataset reduction:",
        f"  {stats['reduction_percentage']:.1f}%",
        "",
        f"Estimated information retention (approximate):",
        f"  {retention_pct:.1f}%",
        "",
        "NOTE: Information retention is an approximation based on",
        "sentence count. It does not guarantee all meaning is preserved.",
        "",
        "=" * 50,
    ]

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"  Text report saved: {filepath}")


# ============================================================
# Function: save_removed_sentences
#
# Purpose:
#     Saves a detailed log of every sentence that was removed,
#     showing which sentence was kept and why.
#
# Input:
#     removed_records - List of dicts from the refinement step.
#     filepath        - Output file path string.
#
# Output:
#     None. Writes file to disk.
#
# Why it exists:
#     This is critical for debugging and validating the algorithm.
#     Without this file, it is impossible to verify that the
#     system is making correct decisions.
# ============================================================
def save_removed_sentences(removed_records, filepath):
    lines = [
        "=" * 60,
        "REMOVED SENTENCES LOG",
        "=" * 60,
        f"Total removed: {len(removed_records)}",
        "",
    ]

    for idx, record in enumerate(removed_records, start=1):
        lines.append(f"--- Entry {idx} ---")
        lines.append("")
        lines.append("REMOVED:")
        lines.append(f"  {record['removed']}")
        lines.append("")
        lines.append("KEPT:")
        lines.append(f"  {record['kept']}")
        lines.append("")
        lines.append(f"SEMANTIC SIMILARITY:  {record['semantic_score']}")
        lines.append(f"TF-IDF SCORE:         {record['tfidf_score']}")
        lines.append(f"REDUNDANCY SCORE:     {record['redundancy_score']}")
        lines.append("")
        lines.append("REASON:")
        lines.append(f"  {record['reason']}")
        lines.append("")
        lines.append("-" * 60)
        lines.append("")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"  Removed sentences log saved: {filepath}")


# ============================================================
# Function: compute_stats
#
# Purpose:
#     Calculates the final statistics dictionary from raw counts.
#
# Input:
#     original_count    - Int. Total sentences in raw file.
#     exact_dupes       - Int. Exact duplicates removed.
#     semantic_dupes    - Int. Semantic duplicates removed.
#     final_count       - Int. Sentences in refined dataset.
#
# Output:
#     A dict with all stats, including computed reduction percentage.
#
# Why it exists:
#     Centralizes stat computation so reporting functions stay clean.
# ============================================================
def compute_stats(original_count, exact_dupes, semantic_dupes, final_count):
    total_removed = exact_dupes + semantic_dupes
    if original_count > 0:
        reduction_pct = (total_removed / original_count) * 100
    else:
        reduction_pct = 0.0

    return {
        "original_sentences":       original_count,
        "exact_duplicates_removed": exact_dupes,
        "semantic_duplicates_removed": semantic_dupes,
        "final_sentences":          final_count,
        "reduction_percentage":     round(reduction_pct, 2)
    }
