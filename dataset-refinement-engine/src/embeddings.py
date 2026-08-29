"""
embeddings.py

Loads a pretrained sentence embedding model and converts
sentences into numerical vectors (embeddings).

Embeddings capture the MEANING of a sentence, not just its words.
Two sentences with completely different words but similar meanings
will have embeddings that are close together in vector space.

Model used: all-MiniLM-L6-v2 (from sentence-transformers)
  - Small and fast: only ~80MB
  - High quality for general English text
  - Widely used in NLP research and industry
"""

from sentence_transformers import SentenceTransformer
import numpy as np


# ============================================================
# Function: load_embedding_model
#
# Purpose:
#     Loads the pretrained sentence embedding model.
#     Downloads it automatically on first use.
#
# Input:
#     model_name - String name of the model to load.
#                  Default: "all-MiniLM-L6-v2"
#
# Output:
#     A SentenceTransformer model object.
#
# How it works:
#     SentenceTransformer downloads the model from HuggingFace
#     Hub and caches it locally. Subsequent runs use the cache.
#
# Why it exists:
#     Loading the model is separated so main.py can load it once
#     and reuse it, avoiding repeated expensive disk reads.
# ============================================================
def load_embedding_model(model_name="all-MiniLM-L6-v2"):
    print(f"  Loading embedding model: {model_name}")
    print("  (This may download ~80MB on first run. Subsequent runs use cache.)")
    model = SentenceTransformer(model_name)
    print("  Model loaded successfully.")
    return model


# ============================================================
# Function: generate_embeddings
#
# Purpose:
#     Converts a list of sentences into embedding vectors.
#
# Input:
#     model     - A loaded SentenceTransformer model.
#     sentences - List of sentence strings.
#
# Output:
#     A NumPy array of shape (n_sentences, embedding_dim).
#     Each row is the embedding vector for one sentence.
#     For all-MiniLM-L6-v2, embedding_dim = 384.
#
# How it works:
#     The model processes all sentences and returns one
#     dense vector per sentence. Sentences with similar meanings
#     produce similar vectors.
#
# Why it exists:
#     Embeddings are needed for semantic similarity computation.
#     They capture meaning in a way that simple word counting cannot.
#
# Edge cases:
#     The model handles empty or very short sentences gracefully,
#     but results for very short sentences may be less reliable.
# ============================================================
def generate_embeddings(model, sentences):
    print(f"  Generating embeddings for {len(sentences)} sentences...")

    # batch_size=64 is a good balance of speed and memory usage
    # show_progress_bar gives user feedback during processing
    embeddings = model.encode(
        sentences,
        batch_size=64,
        show_progress_bar=True,
        convert_to_numpy=True
    )

    print(f"  Embeddings generated. Shape: {embeddings.shape}")
    return embeddings
