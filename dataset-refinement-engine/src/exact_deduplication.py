"""
exact_deduplication.py

Removes sentences that are exactly identical (character for character).
This is the simplest and safest first step of dataset refinement.
"""


# ============================================================
# Function: remove_exact_duplicates
#
# Purpose:
#     Removes sentences that appear more than once in the list.
#
# Input:
#     sentences - List of cleaned sentence strings.
#
# Output:
#     A tuple: (unique_sentences, stats_dict)
#       - unique_sentences: list of sentences with exact dupes removed
#       - stats_dict: dict with counts for reporting
#
# How it works:
#     A Python set is used to remember sentences already seen.
#     When a sentence is encountered again, it is skipped.
#     The first occurrence of each sentence is always kept.
#
# Why it exists:
#     Exact duplicates waste training capacity and bias the model
#     toward repeated content. Removing them is safe because no
#     information is lost — one copy is always preserved.
#
# Edge cases:
#     Empty strings are ignored.
#     Comparison is case-sensitive: "CPU" != "cpu"
#     (Normalization happens in preprocessing, not here.)
# ============================================================
def remove_exact_duplicates(sentences):
    seen = set()          # Tracks sentences we have already kept
    unique_sentences = [] # Result list
    duplicate_count = 0   # How many duplicates were found

    for sentence in sentences:
        if not sentence:
            continue  # skip empty strings

        if sentence in seen:
            # We have seen this exact sentence before → it's a duplicate
            duplicate_count += 1
        else:
            # First time we see this sentence → keep it
            seen.add(sentence)
            unique_sentences.append(sentence)

    stats = {
        "original_count":       len(sentences),
        "exact_duplicates_removed": duplicate_count,
        "remaining_count":      len(unique_sentences)
    }

    return unique_sentences, stats
