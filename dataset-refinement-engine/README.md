# AI Training Dataset Refinement Engine

> **Version 1.0 — Non-LLM Extractive Refinement**

---

## 1. Project Title

**AI Training Dataset Refinement Engine**

---

## 2. Problem Statement

When building AI or machine learning models, the quality of the training dataset directly affects the quality of the model.

Raw datasets collected from textbooks, websites, or manual annotation often contain:

- **Exact duplicate sentences** — the same sentence appears multiple times
- **Near-duplicate sentences** — the same sentence with minor wording changes
- **Semantic redundancy** — sentences with different words but identical meaning
- **Unnecessary repetition** — concepts stated too many times without new information

Training a model on such a dataset wastes compute resources and may bias the model toward repeated content.

---

## 3. Why Dataset Refinement Is Important

| Problem | Impact |
|---|---|
| Exact duplicates | Model sees same data too many times → overfitting |
| Near-duplicates | Wasted training tokens |
| Semantic redundancy | Model learns nothing new from repeated concepts |
| Bloated dataset | Slower training, higher compute cost |

A **refined dataset** that preserves all unique information but removes unnecessary repetition can:

- Reduce training time
- Reduce storage requirements
- Potentially maintain or improve model performance

> ⚠️ This is a hypothesis. The actual impact depends on the model and task. See **Research Goal** below.

---

## 4. Project Objective

Build a pipeline that:

1. Reads a raw `.txt` dataset (one sentence per line)
2. Removes exact duplicates
3. Detects near-duplicates using TF-IDF
4. Detects semantic duplicates using sentence embeddings
5. Applies an information check before removing any sentence
6. Generates a refined `.txt` file with less redundancy
7. Produces reports explaining what was removed and why

---

## 5. How the Algorithm Works

```
Raw Dataset (.txt)
        ↓
  Text Cleaning
        ↓
  Sentence Splitting
        ↓
  Exact Duplicate Detection (Python set)
        ↓
  TF-IDF Matrix → Candidate Pair Filtering
        ↓
  Sentence Embeddings (all-MiniLM-L6-v2)
        ↓
  Semantic Similarity (Cosine Similarity)
        ↓
  Redundancy Score (semantic × 0.7 + lexical × 0.3)
        ↓
  Information Check (unique meaningful words)
        ↓
  Keep / Remove Decision
        ↓
  Refined Dataset + Reports
```

**Key principle: Similarity ≠ Redundancy**

```
S1: Python is a programming language.
S2: Python is a programming language used in data science.
```

S2 is similar to S1 but adds new information. The engine keeps both.

---

## 6. Architecture

```
dataset-refinement-engine/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── raw/
│   │   └── computer_science_1000.txt     ← Input dataset
│   │
│   └── output/
│       ├── refined.txt                   ← Main output
│       ├── refinement_report.txt         ← Human-readable summary
│       ├── removed_sentences.txt         ← Detailed removal log
│       └── report.json                   ← Machine-readable stats
│
├── src/
│   ├── main.py                 ← Entry point: run this
│   ├── config.py               ← All thresholds and settings
│   ├── preprocessing.py        ← File reading, text cleaning
│   ├── exact_deduplication.py  ← Python set-based exact removal
│   ├── lexical_similarity.py   ← TF-IDF + Jaccard similarity
│   ├── embeddings.py           ← Load model, generate vectors
│   ├── semantic_similarity.py  ← Cosine similarity on embeddings
│   ├── redundancy.py           ← Scoring + information check
│   ├── refinement.py           ← Main pipeline orchestration
│   ├── reporting.py            ← Output file generation
│   └── generate_dataset.py     ← Dataset creation helper
│
├── tests/
│   ├── test_preprocessing.py
│   ├── test_exact_deduplication.py
│   └── test_similarity.py
│
└── docs/
    └── algorithm.pdf
```

---

## 7. Technologies Used

| Library | Purpose |
|---|---|
| `scikit-learn` | TF-IDF vectorization, cosine similarity |
| `sentence-transformers` | Pretrained sentence embedding model |
| `numpy` | Numerical array operations |
| `pytest` | Unit testing |

**No LLM is used in Version 1.**

---

## 8. Installation

```bash
# Clone or download the project
# Then install dependencies:
pip install -r requirements.txt
```

> On first run, the embedding model (~80MB) will be downloaded automatically from HuggingFace Hub.

---

## 9. How to Run

### Step 1: Generate the dataset (only needed once)
```bash
python src/generate_dataset.py
```

### Step 2: Run the refinement engine
```bash
python src/main.py
```

### Step 3: Run the tests
```bash
python -m pytest tests/ -v
```

---

## 10. Input Format

A plain `.txt` file with **one sentence per line**.

```
A computer is an electronic device that processes data.
The CPU is the central processing unit of a computer.
CPU stands for Central Processing Unit.
RAM stands for Random Access Memory.
...
```

Configure the input path in `src/config.py`:
```python
INPUT_FILE = os.path.join(PROJECT_ROOT, "data", "raw", "computer_science_1000.txt")
```

---

## 11. Output Format

### `refined.txt`
The cleaned dataset. One sentence per line. Exact and semantic duplicates removed.

### `report.json`
```json
{
    "original_sentences": 1000,
    "exact_duplicates_removed": 604,
    "semantic_duplicates_removed": 13,
    "final_sentences": 383,
    "reduction_percentage": 61.7
}
```

### `refinement_report.txt`
Human-readable plain text summary including estimated information retention.

### `removed_sentences.txt`
For every removed sentence:
```
REMOVED:
  CPU stands for Central Processing Unit.

KEPT:
  The CPU is the central processing unit of a computer.

SEMANTIC SIMILARITY:  0.9312
TF-IDF SCORE:         0.6841
REDUNDANCY SCORE:     0.8723

REASON:
  High semantic similarity, high redundancy score, and low additional information.
```

---

## 12. Example

### Raw input (3 lines):
```
Java is a programming language.
Java is a popular programming language.
Java is a programming language used to build applications.
```

### Refined output (1 line):
```
Java is a programming language used to build applications.
```

The engine keeps the most informative sentence.

---

## 13. Algorithm Limitations

- **Semantic similarity is not perfect.** Embedding models can make mistakes, especially for domain-specific technical terms.
- **Thresholds require tuning.** The default values (`SEMANTIC_SIMILARITY_THRESHOLD = 0.85`) are experimental starting points.
- **Information retention is approximate.** The engine uses word count as a proxy for information; it cannot guarantee all meaning is preserved.
- **Extractive only.** The engine selects existing sentences. It does not generate new, combined sentences.
- **Language dependent.** The model works best for standard English text.

---

## 14. Configurable Parameters

All thresholds are in `src/config.py`:

```python
TFIDF_CANDIDATE_THRESHOLD     = 0.40   # Pre-filter threshold
SEMANTIC_SIMILARITY_THRESHOLD = 0.85   # Main semantic threshold
REDUNDANCY_SCORE_THRESHOLD    = 0.80   # Final decision threshold
SEMANTIC_WEIGHT               = 0.70   # Weight in redundancy score
LEXICAL_WEIGHT                = 0.30   # Weight in redundancy score
MIN_UNIQUE_WORDS_TO_KEEP      = 3      # Information check threshold
```

> ⚠️ These are experimental values. They are NOT scientifically optimal. Tune them for your specific dataset.

---

## 15. Future LLM Integration

Version 1 establishes a non-LLM baseline. An LLM can be inserted at two points in a future version:

### Option A: LLM as Judge
After the embedding step detects candidate pairs, an LLM can verify:
> "Does sentence B add new information compared to sentence A?"

This replaces the simple word-count information check with genuine semantic reasoning.

### Option B: LLM for Abstractive Refinement
Instead of selecting one sentence from a redundant group, an LLM could generate a new, combined sentence that merges the best parts of all candidates.

**Future architecture:**
```
Embeddings → Semantic Similarity → Candidate Pairs
                                         ↓
                                    LLM Judge
                                    (GPT / Gemini / Claude)
                                         ↓
                              Confirmed Redundant / Keep
                                         ↓
                               NLI Verification
                                         ↓
                               Refined Dataset
```

---

## 16. Training Experiment Plan (Version 4)

The long-term goal is to run this experiment:

```
RAW DATASET (1000 sentences)
        ↓
   Train Model A

REFINED DATASET (~383 sentences)
        ↓
   Train Model B

        ↓

Compare:
  Accuracy    | Loss
  Training time | Tokens used
  Dataset size  | Generalization
```

**Hypothesis:**
> A refined dataset may require fewer training tokens while maintaining or improving downstream model performance.

This has NOT been proven yet. The experiment must be run before any claim is made.

---

## 17. Actual Results (from running on the 1000-line dataset)

| Metric | Value |
|---|---|
| Original sentences | 1000 |
| Exact duplicates removed | 604 |
| Semantic duplicates removed | 13 |
| Final sentences | 383 |
| Dataset reduction | 61.7% |
| TF-IDF candidate pairs found | 153 |

---

## 18. Version Roadmap

```
VERSION 1 (current)
  Python NLP engine
  Non-LLM refinement
  1000-line dataset
  Actual results

VERSION 2
  MERN web dashboard
  Upload .txt → run refinement → download results
  Visual statistics

VERSION 3
  LLM + NLI verification
  Better information retention

VERSION 4
  Model A (raw) vs Model B (refined)
  Benchmark comparison
```
