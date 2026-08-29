"""
calibration.py

This module contains the calibration dataset (positive paraphrase pairs and hard
negative pairs) and the threshold-calibration and performance evaluation logic.
It determines the optimal Cross-Encoder threshold to classify sentence pairs as
semantic duplicates or not.

Algorithm:
1. Evaluate all positive and negative calibration pairs.
2. Generate embedding cosine similarity (Bi-Encoder) and Cross-Encoder scores.
3. Scan Cross-Encoder threshold candidates (0.0 to 1.0) to find the threshold that
   maximizes the F1-score.
4. Calculate Precision, Recall, F1-score, and the Confusion Matrix at the optimal threshold.
5. Print a detailed diagnostic report, listing false positives and false negatives.
"""

import sys
import os
import numpy as np
from sklearn.metrics import precision_recall_fscore_support, confusion_matrix

# Add parent directory to path if run as script
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import EMBEDDING_MODEL_NAME, CROSS_ENCODER_MODEL_NAME, CALIBRATION_METRIC
from embeddings import load_embedding_model, generate_embeddings
from semantic_similarity import (
    load_cross_encoder_model,
    compute_semantic_similarity,
    compute_cross_encoder_scores_batch
)

# ----------------------------------------------------------------------
# CALIBRATION DATASET
# ----------------------------------------------------------------------
# 35 Positive Pairs (paraphrases: different wording, same meaning)
POSITIVE_PAIRS = [
    ("Java is an object-oriented programming language.", "Java follows the object-oriented programming paradigm."),
    ("A CPU executes instructions.", "The processor runs computer instructions."),
    ("Arrays store elements in contiguous memory locations.", "An array holds data in consecutive memory slots."),
    ("The student passed the exam.", "The pupil was successful in the test."),
    ("Binary search divides the search space in half.", "A binary search algorithm halves the remaining lookup interval."),
    ("A stack is a Last In First Out structure.", "Stacks operate on a LIFO queue system."),
    ("The operating system manages hardware resources.", "An OS controls the physical components of the computer."),
    ("Git is a distributed version control system.", "Git tracks source code changes in a decentralized manner."),
    ("Data stored in RAM is lost when the power goes out.", "Random Access Memory is volatile and cleared upon shutdown."),
    ("Dijkstra's algorithm finds the shortest path in a graph.", "Dijkstra's method computes the quickest route between nodes."),
    ("An algorithm is a step-by-step problem-solving procedure.", "Algorithms are structured recipes for computation."),
    ("A compiler translates source code into machine code.", "Compilers convert programming instructions into executable binary."),
    ("SQL is used to query relational databases.", "Relational database tables are queried using SQL."),
    ("A queue is a First In First Out data structure.", "Queues process elements in a FIFO fashion."),
    ("A deadlock occurs when two threads wait indefinitely.", "Deadlocks happen when processes block each other permanently."),
    ("Encryption converts plain text into cipher text.", "Data is scrambled into an unreadable format using encryption."),
    ("HTTP is the protocol for web communication.", "Web pages are transferred across the network via HTTP."),
    ("A function is a reusable block of code.", "Subroutines are snippets of code that can be called repeatedly."),
    ("The BIOS initializes hardware during boot.", "The motherboard firmware starts up the system components."),
    ("NoSQL databases are designed for unstructured data.", "Unstructured information is stored in non-relational NoSQL systems."),
    ("A variable is a named storage location.", "Variables act as labeled memory containers."),
    ("A monitor is an output device that displays visual information.", "Monitors show graphical outputs to the user."),
    ("A web browser retrieves and displays web pages.", "Websites are fetched and rendered by web browsers."),
    ("Python is an interpreted, high-level language.", "Python code is executed by an interpreter rather than being pre-compiled."),
    ("A class is a blueprint for creating objects.", "Classes define the template from which objects are constructed."),
    ("SSDs are faster than HDDs because they have no moving parts.", "Solid-state drives outperform hard disks due to their lack of mechanical components."),
    ("The internet is a global network of computers.", "The internet connects computer systems worldwide."),
    ("Software is a set of instructions for the computer.", "Computer programs are collections of commands that direct hardware."),
    ("A MAC address is a unique hardware identifier.", "Network interface cards are assigned a distinct MAC address."),
    ("DDR4 and DDR5 are types of RAM.", "RAM comes in varieties such as DDR4 and DDR5."),
    ("A process is a program in execution.", "Processes represent active, running instances of software."),
    ("A thread is the smallest unit of execution.", "Threads are the fundamental pathways of execution within a process."),
    ("Firewalls block unauthorized network access.", "Unwanted network traffic is filtered out by firewalls."),
    ("Hash tables offer constant time complexity on average.", "Lookup operations in a hash map take O(1) time under typical conditions."),
    ("A local variable is only accessible inside its function.", "Variables declared in a function cannot be accessed outside of it.")
]

# 35 Hard Negative Pairs (related topics/words but different meaning/claims)
NEGATIVE_PAIRS = [
    ("Binary search requires sorted data.", "Binary search is faster than linear search."),
    ("The student passed the exam.", "The student failed the exam."),
    ("A CPU executes instructions.", "A GPU performs parallel graphics operations."),
    ("RAM is volatile memory.", "ROM is non-volatile memory."),
    ("An array is a contiguous memory structure.", "A linked list is a connected node structure."),
    ("Git push uploads local commits.", "Git pull downloads remote changes."),
    ("HTTP is a secure web protocol.", "HTTPS is a secure web protocol."),
    ("The operating system manages memory.", "The operating system manages the file system."),
    ("A compiler translates source code.", "An interpreter executes source code directly."),
    ("A stack is a LIFO data structure.", "A queue is a FIFO data structure."),
    ("Dijkstra's algorithm finds the shortest path.", "Kruskal's algorithm finds the minimum spanning tree."),
    ("Windows is an open-source operating system.", "Linux is an open-source operating system."),
    ("Primary keys uniquely identify a row.", "Foreign keys link rows in different tables."),
    ("A class is a blueprint for objects.", "An object is an instance of a class."),
    ("A process scheduler determines which process runs next.", "A zombie process has finished but remains in the table."),
    ("JSON is a format for data exchange.", "XML is a markup language for data representation."),
    ("A database stores structured data.", "A file system stores raw files."),
    ("TCP ensures reliable data transfer.", "UDP allows fast, unreliable data transfer."),
    ("The student was happy with the grade.", "The student was unhappy with the grade."),
    ("Binary search runs in logarithmic time.", "Linear search runs in linear time."),
    ("Bubble sort is efficient for large datasets.", "Quick sort is efficient for large datasets."),
    ("A firewall monitors network traffic.", "A router forwards network packets."),
    ("A local variable is defined inside a function.", "A global variable is accessible throughout the program."),
    ("Python is a high-level language.", "C is a low-level language."),
    ("A keyboard is an input device.", "A monitor is an output device."),
    ("SSDs use flash memory.", "HDDs use magnetic platters."),
    ("A stack overflow occurs when the stack is full.", "A deadlock occurs when threads are waiting."),
    ("Software is the set of instructions.", "Hardware refers to the physical components."),
    ("DDR4 is a common type of RAM.", "SRAM is a fast cache memory."),
    ("A path specifies a file's location.", "A file extension indicates the file type."),
    ("Mutexes prevent race conditions.", "A deadlock is a waiting loop."),
    ("A zombie process is finished.", "An active process is running on the CPU."),
    ("Web browsers display pages.", "Web servers host pages."),
    ("NAT maps private IPs to public.", "DHCP assigns IP addresses."),
    ("A tree has at most one parent.", "A graph vertices can have multiple connections.")
]


# ============================================================
# Function: calibrate_thresholds
#
# Purpose:
#     Finds the optimal Cross-Encoder decision threshold using the calibration dataset.
#
# Inputs:
#     embedding_model     - Loaded SentenceTransformer model.
#     cross_encoder_model - Loaded CrossEncoder model.
#
# Outputs:
#     A dictionary containing:
#       - "optimal_threshold": float, optimal Cross-Encoder decision threshold.
#       - "precision": float, precision at optimal threshold.
#       - "recall": float, recall at optimal threshold.
#       - "f1": float, F1-score at optimal threshold.
#       - "confusion_matrix": dict with TP, FP, TN, FN.
#       - "details": list of dicts with detailed scores and classifications for all pairs.
#
# Algorithm:
#     1. Gather all calibration pairs (positive and negative).
#     2. Generate Sentence Transformer embeddings for all sentences.
#     3. Compute pairwise cosine similarity for all pairs (embedding similarity).
#     4. Evaluate all pairs in a batch using the Cross-Encoder.
#     5. Iterate Cross-Encoder threshold from 0.0 to 1.0 (step 0.01) to find the threshold
#        maximizing the F1-score.
#     6. Return the threshold, metrics, and details.
#
# Computational Complexity:
#     Time: O(N * (D + L^2)) where N is the number of calibration pairs, D is the embedding
#           dimension (384), and L is the average sentence length. Specifically:
#           - Embedding generation: O(N * D)
#           - Cosine similarity: O(N * D)
#           - Cross-Encoder inference: O(N * L^2) due to Transformer self-attention.
#     Space: O(N * D) to hold embeddings and O(N) to hold scores.
# ============================================================
def calibrate_thresholds(embedding_model, cross_encoder_model):
    print("  Evaluating calibration dataset...")
    
    # Label mapping: 1 for Positive (Duplicate), 0 for Negative (Not duplicate)
    pairs = []
    labels = []
    
    for s1, s2 in POSITIVE_PAIRS:
        pairs.append((s1, s2))
        labels.append(1)
        
    for s1, s2 in NEGATIVE_PAIRS:
        pairs.append((s1, s2))
        labels.append(0)
        
    # Extract unique sentences to generate embeddings efficiently
    unique_sentences = list(set([s for pair in pairs for s in pair]))
    sent_to_idx = {sent: idx for idx, sent in enumerate(unique_sentences)}
    
    # Generate embeddings
    embeddings = generate_embeddings(embedding_model, unique_sentences)
    
    # Evaluate Cross-Encoder in batch
    print(f"  Batch evaluating {len(pairs)} calibration pairs with Cross-Encoder...")
    ce_scores = compute_cross_encoder_scores_batch(cross_encoder_model, pairs, batch_size=32)
    
    # Evaluate Bi-Encoder embedding cosine similarities
    bi_scores = []
    for s1, s2 in pairs:
        emb1 = embeddings[sent_to_idx[s1]]
        emb2 = embeddings[sent_to_idx[s2]]
        bi_scores.append(compute_semantic_similarity(emb1, emb2))
        
    # Calibration sweep for optimal Cross-Encoder threshold
    best_metric = -1.0
    best_threshold = 0.50
    best_precision = 0.0
    best_recall = 0.0
    
    # Sweep through thresholds
    threshold_candidates = np.arange(0.0, 1.01, 0.01)
    for thresh in threshold_candidates:
        preds = [1 if score >= thresh else 0 for score in ce_scores]
        p, r, f, _ = precision_recall_fscore_support(labels, preds, average='binary', zero_division=0)
        
        # Calculate metric based on configuration
        if CALIBRATION_METRIC == "f0.5":
            if (0.25 * p + r) > 0:
                metric_value = 1.25 * (p * r) / (0.25 * p + r)
            else:
                metric_value = 0.0
        else: # default "f1"
            metric_value = f
            
        # Select threshold maximizing the target metric
        if metric_value > best_metric:
            best_metric = metric_value
            best_threshold = thresh
            best_precision = p
            best_recall = r
        elif metric_value == best_metric and metric_value > 0:
            # Tie-break with higher precision
            if p > best_precision:
                best_precision = p
                best_recall = r
                best_threshold = thresh
                
    # Re-evaluate optimal threshold to get confusion matrix
    final_preds = [1 if score >= best_threshold else 0 for score in ce_scores]
    tn, fp, fn, tp = confusion_matrix(labels, final_preds).ravel()
    
    details = []
    for idx, (s1, s2) in enumerate(pairs):
        details.append({
            "sentence_a": s1,
            "sentence_b": s2,
            "label": labels[idx],
            "bi_score": bi_scores[idx],
            "ce_score": ce_scores[idx],
            "predicted": final_preds[idx]
        })
        
    return {
        "optimal_threshold": float(best_threshold),
        "precision": float(best_precision),
        "recall": float(best_recall),
        "f1": float(1.25 * (best_precision * best_recall) / (0.25 * best_precision + best_recall) if CALIBRATION_METRIC == "f0.5" and (0.25 * best_precision + best_recall) > 0 else precision_recall_fscore_support(labels, final_preds, average='binary', zero_division=0)[2]),
        "metric_name": CALIBRATION_METRIC.upper(),
        "metric_score": float(best_metric),
        "confusion_matrix": {
            "TP": int(tp),
            "FP": int(fp),
            "TN": int(tn),
            "FN": int(fn)
        },
        "details": details
    }


# ============================================================
# Function: print_calibration_report
#
# Purpose:
#     Formats and prints a comprehensive calibration report to stdout.
#
# Inputs:
#     calib_results - The dictionary returned by calibrate_thresholds.
#
# Outputs:
#     None (prints to stdout).
# ============================================================
def print_calibration_report(calib_results):
    thresh = calib_results["optimal_threshold"]
    p = calib_results["precision"]
    r = calib_results["recall"]
    metric_name = calib_results.get("metric_name", "F1")
    metric_score = calib_results.get("metric_score", calib_results["f1"])
    cm = calib_results["confusion_matrix"]
    
    print("\n" + "=" * 60)
    print("      CROSS-ENCODER THRESHOLD CALIBRATION REPORT")
    print("=" * 60)
    print(f"Optimal Cross-Encoder Threshold: {thresh:.4f}")
    print("-" * 60)
    print("METRICS:")
    print(f"  Precision : {p:.4f}")
    print(f"  Recall    : {r:.4f}")
    print(f"  {metric_name}-Score  : {metric_score:.4f}")
    print("-" * 60)
    print("CONFUSION MATRIX:")
    print(f"  True Positives  (TP) : {cm['TP']:2d}  |  False Positives (FP) : {cm['FP']:2d}")
    print(f"  True Negatives  (TN) : {cm['TN']:2d}  |  False Negatives (FN) : {cm['FN']:2d}")
    print("-" * 60)
    
    # Collect False Positives and False Negatives
    fps = []
    fns = []
    for item in calib_results["details"]:
        if item["label"] == 0 and item["predicted"] == 1:
            fps.append(item)
        elif item["label"] == 1 and item["predicted"] == 0:
            fns.append(item)
            
    print("FALSE POSITIVES (Model predicted duplicate, but they are different meanings):")
    if not fps:
        print("  None! Excellent precision.")
    else:
        for idx, item in enumerate(fps, start=1):
            print(f"  {idx}. A: \"{item['sentence_a']}\"")
            print(f"     B: \"{item['sentence_b']}\"")
            print(f"     Bi-Encoder Cos Sim: {item['bi_score']:.4f} | Cross-Encoder: {item['ce_score']:.4f}")
            print()
            
    print("FALSE NEGATIVES (Model predicted non-duplicate, but they are semantic duplicates):")
    if not fns:
        print("  None! Excellent recall.")
    else:
        for idx, item in enumerate(fns, start=1):
            print(f"  {idx}. A: \"{item['sentence_a']}\"")
            print(f"     B: \"{item['sentence_b']}\"")
            print(f"     Bi-Encoder Cos Sim: {item['bi_score']:.4f} | Cross-Encoder: {item['ce_score']:.4f}")
            print()
    print("=" * 60 + "\n")


if __name__ == "__main__":
    # If run as main, perform calibration and print report
    print("Loading models for calibration...")
    emb_model = load_embedding_model(EMBEDDING_MODEL_NAME)
    ce_model = load_cross_encoder_model(CROSS_ENCODER_MODEL_NAME)
    
    results = calibrate_thresholds(emb_model, ce_model)
    print_calibration_report(results)
