"""
preprocessing.py

Handles reading the raw .txt file, cleaning text, and splitting
into individual sentences. This is the first step in the pipeline.
"""

import re
import os


# ============================================================
# Function: read_file
#
# Purpose:
#     Safely reads a .txt file and returns its raw content.
#
# Input:
#     filepath - String path to the .txt file.
#
# Output:
#     A single string containing the full file content.
#
# How it works:
#     Opens the file with UTF-8 encoding (safe for most text).
#     If the file does not exist, a clear error is raised.
#
# Why it exists:
#     Centralizing file reading lets other modules stay clean.
#
# Edge cases:
#     Handles missing files with a descriptive error message.
# ============================================================
def read_file(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(
            f"Input file not found: {filepath}\n"
            "Please make sure the file exists at the path above."
        )
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    return content


# ============================================================
# Function: clean_sentence
#
# Purpose:
#     Normalizes a single sentence by removing extra whitespace,
#     fixing spacing around punctuation, and stripping edges.
#
# Input:
#     sentence - A raw string (one sentence).
#
# Output:
#     A cleaned string, or empty string if input is blank.
#
# How it works:
#     1. Strips leading/trailing whitespace.
#     2. Replaces multiple internal spaces with a single space.
#     3. Fixes spacing after periods, commas, etc.
#
# Why it exists:
#     Raw datasets often have inconsistent spacing and formatting.
#     Cleaning ensures fair comparison during similarity checks.
#
# IMPORTANT:
#     We do NOT lowercase or remove words like "not", "no",
#     "never" because these change meaning significantly.
# ============================================================
def clean_sentence(sentence):
    if not sentence:
        return ""

    # Strip leading/trailing whitespace
    sentence = sentence.strip()

    # Replace multiple spaces/tabs/newlines inside the sentence
    # with a single space
    sentence = re.sub(r'\s+', ' ', sentence)

    # Remove leading/trailing quotation marks that appear alone
    sentence = sentence.strip('"').strip("'").strip()

    return sentence


# ============================================================
# Function: split_into_sentences
#
# Purpose:
#     Takes raw file content and splits it into individual
#     sentences, one per element in the returned list.
#
# Input:
#     content - Full raw string content of the file.
#
# Output:
#     A list of cleaned, non-empty sentence strings.
#
# How it works:
#     1. Splits the content by newline characters first, since
#        the dataset stores one sentence per line.
#     2. Further splits on sentence-ending punctuation (., !, ?)
#        to handle files where multiple sentences share a line.
#     3. Cleans each resulting sentence.
#     4. Filters out empty strings.
#
# Why it exists:
#     The pipeline needs individual sentences as the atomic unit
#     of comparison. This function provides that list.
#
# Edge cases:
#     Blank lines in the file are ignored.
#     Lines with only whitespace are ignored.
# ============================================================
def split_into_sentences(content):
    # Step 1: Split by newline first (dataset is line-based)
    lines = content.split('\n')

    sentences = []

    for line in lines:
        line = line.strip()
        if not line:
            continue  # skip empty lines

        # Step 2: Further split on sentence-ending punctuation
        # This handles lines like: "CPU is fast. RAM is memory."
        # Pattern: split after . ! ? but only when followed by space+capital
        # We use a simple approach: if line has no period issues, keep as-is
        parts = re.split(r'(?<=[.!?])\s+(?=[A-Z])', line)

        for part in parts:
            cleaned = clean_sentence(part)
            if cleaned:
                sentences.append(cleaned)

    return sentences


# ============================================================
# Function: preprocess
#
# Purpose:
#     Main entry point for preprocessing. Reads the file,
#     splits it into sentences, and returns the list.
#
# Input:
#     filepath - Path string to the raw .txt file.
#
# Output:
#     A list of cleaned sentence strings.
#
# How it works:
#     Calls read_file() then split_into_sentences() in sequence.
#
# Why it exists:
#     Provides a single clean function for main.py to call.
# ============================================================
def preprocess(filepath):
    print(f"  Reading file: {filepath}")
    content = read_file(filepath)
    sentences = split_into_sentences(content)
    print(f"  Loaded {len(sentences)} sentences.")
    return sentences
