"""
stylometry.py — Enhanced Stylometric Feature Extraction Engine (v2.0)

Computes a rich set of linguistic features from text input to distinguish
human-written text from AI-generated content.

Original Features:
  • Mean sentence length
  • Standard deviation of sentence lengths
  • Burstiness  (std / mean)  — humans are "bursty", AI is uniform
  • Repetition density  (repeated words / total words)
  • Lexical diversity  (unique words / total words)

New Features (v2.0):
  • Sentence Variation Score  — structural diversity across sentences
  • Perplexity Approximation  — lightweight proxy for text complexity
  • Stopword Ratio  — proportion of stopwords in text
  • Punctuation Variance  — irregularity in punctuation usage
  • Word Frequency Uniformity  — detects over-reliance on certain words
"""

import re
import math
import string
from collections import Counter

import nltk
import numpy as np

# Download the sentence tokenizer model once (idempotent)
nltk.download("punkt_tab", quiet=True)

# ─────────────────────────────────────────────────────────────────
# Common English stopwords (lightweight, no extra NLTK data needed)
# ─────────────────────────────────────────────────────────────────
STOPWORDS = frozenset({
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves",
    "you", "your", "yours", "yourself", "yourselves",
    "he", "him", "his", "himself", "she", "her", "hers", "herself",
    "it", "its", "itself", "they", "them", "their", "theirs", "themselves",
    "what", "which", "who", "whom", "this", "that", "these", "those",
    "am", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "having", "do", "does", "did", "doing",
    "a", "an", "the", "and", "but", "if", "or", "because", "as",
    "until", "while", "of", "at", "by", "for", "with", "about",
    "against", "between", "through", "during", "before", "after",
    "above", "below", "to", "from", "up", "down", "in", "out",
    "on", "off", "over", "under", "again", "further", "then", "once",
    "here", "there", "when", "where", "why", "how", "all", "both",
    "each", "few", "more", "most", "other", "some", "such", "no",
    "nor", "not", "only", "own", "same", "so", "than", "too",
    "very", "s", "t", "can", "will", "just", "don", "should", "now",
})


# ═══════════════════════════════════════════════════════════════════
# Tokenizers
# ═══════════════════════════════════════════════════════════════════

def _tokenize_sentences(text: str) -> list[str]:
    """Split text into sentences using NLTK's Punkt tokenizer."""
    return nltk.sent_tokenize(text)


def _tokenize_words(text: str) -> list[str]:
    """Return a lowercased list of alphabetic word tokens."""
    return [w.lower() for w in text.split() if w.isalpha()]


# ═══════════════════════════════════════════════════════════════════
# Original Features (preserved for backward compatibility)
# ═══════════════════════════════════════════════════════════════════

def compute_sentence_lengths(text: str) -> list[int]:
    """
    Return the word-count of each sentence.
    E.g. ["Hello world.", "How are you?"] → [2, 3]
    """
    sentences = _tokenize_sentences(text)
    return [len(s.split()) for s in sentences if s.strip()]


def compute_burstiness(sentence_lengths: list[int]) -> tuple[float, float, float]:
    """
    Burstiness = std_dev / mean of sentence lengths.
    Returns (mean, std_dev, burstiness).

    High burstiness → likely human (variable sentence structures)
    Low burstiness  → likely AI (uniform sentence lengths)

    If only one sentence exists, std_dev and burstiness are 0.
    """
    if not sentence_lengths:
        return (0.0, 0.0, 0.0)

    mean = float(np.mean(sentence_lengths))
    std = float(np.std(sentence_lengths))
    burstiness = std / mean if mean > 0 else 0.0
    return (mean, std, burstiness)


def compute_repetition_density(text: str) -> float:
    """
    Repetition density = count of repeated word occurrences / total words.
    A "repeated word" is any word that appears more than once.

    High density → more repetitive → suspicious
    Low density  → more varied vocabulary
    """
    words = _tokenize_words(text)
    if not words:
        return 0.0

    counts = Counter(words)
    repeated = sum(c for c in counts.values() if c > 1)
    return repeated / len(words)


def compute_lexical_diversity(text: str) -> float:
    """
    Lexical diversity = unique words / total words.

    High diversity → richer vocabulary → likely human
    Low diversity  → repetitive → suspicious
    """
    words = _tokenize_words(text)
    if not words:
        return 0.0
    return len(set(words)) / len(words)


# ═══════════════════════════════════════════════════════════════════
# NEW Feature A: Sentence Variation Score
# ═══════════════════════════════════════════════════════════════════

def compute_sentence_variation_score(sentence_lengths: list[int]) -> float:
    """
    Measures structural diversity across sentence lengths using the
    coefficient of variation (CV = std / mean), then normalized via
    a sigmoid-like mapping to [0, 1].

    The idea:
      - Humans write with a MIX of short punchy sentences and long
        elaborate ones → high CV → high variation score.
      - AI tends to produce sentences of SIMILAR length → low CV
        → low variation score.

    Normalization:
      We use  score = 1 - exp(-k * CV)  where k=3.
      This maps CV=0 → 0,  CV≈0.5 → 0.78,  CV≈1.0 → 0.95.
      It provides good discrimination in the 0.2–0.7 CV range
      where most real text lives.

    Returns 0.0 if fewer than 2 sentences.
    """
    if len(sentence_lengths) < 2:
        return 0.0

    mean = float(np.mean(sentence_lengths))
    std = float(np.std(sentence_lengths))

    if mean == 0:
        return 0.0

    cv = std / mean  # coefficient of variation

    # Sigmoid-like normalization: maps CV → (0, 1)
    # k=3 gives good separation in the typical CV range
    score = 1.0 - math.exp(-3.0 * cv)
    return round(score, 6)


# ═══════════════════════════════════════════════════════════════════
# NEW Feature B: Perplexity Approximation (Lightweight)
# ═══════════════════════════════════════════════════════════════════

def compute_perplexity_approx(text: str) -> float:
    """
    Lightweight perplexity approximation — NO language model required.

    Combines two signals:
      1. Average word length  (longer words → more complex vocabulary)
      2. Sentence length unpredictability  (entropy of sentence lengths)

    Humans → higher randomness, more unusual word choices → higher score
    AI     → smoother, more predictable patterns → lower score

    Formula:
      raw = (avg_word_length / 10) * 0.5 + sentence_entropy_norm * 0.5

    Returns a value in [0, 1].
    """
    words = _tokenize_words(text)
    if not words:
        return 0.0

    # --- Signal 1: Average word length, normalized to ~[0, 1] ---
    # Most English words are 3–8 chars; dividing by 10 keeps it in range
    avg_word_len = sum(len(w) for w in words) / len(words)
    word_len_norm = min(avg_word_len / 10.0, 1.0)

    # --- Signal 2: Sentence length entropy ---
    # Higher entropy = more unpredictable sentence structure
    sentence_lengths = compute_sentence_lengths(text)
    if len(sentence_lengths) < 2:
        entropy_norm = 0.0
    else:
        total = sum(sentence_lengths)
        if total == 0:
            entropy_norm = 0.0
        else:
            probs = [l / total for l in sentence_lengths]
            entropy = -sum(p * math.log2(p) for p in probs if p > 0)
            # Normalize by max possible entropy (uniform distribution)
            max_entropy = math.log2(len(sentence_lengths))
            entropy_norm = entropy / max_entropy if max_entropy > 0 else 0.0

    # Combine both signals with equal weight
    raw = 0.5 * word_len_norm + 0.5 * entropy_norm
    return round(raw, 6)


# ═══════════════════════════════════════════════════════════════════
# NEW Feature C: Stopword Ratio
# ═══════════════════════════════════════════════════════════════════

def compute_stopword_ratio(text: str) -> float:
    """
    Ratio of stopwords to total words.

    AI-generated text often uses stopwords more uniformly and at a
    slightly higher rate due to grammatically "perfect" constructions.
    Human text tends to be more variable, sometimes omitting articles
    and connectives.

    Returns a value in [0, 1].
    """
    words = _tokenize_words(text)
    if not words:
        return 0.0

    stopword_count = sum(1 for w in words if w in STOPWORDS)
    return round(stopword_count / len(words), 6)


# ═══════════════════════════════════════════════════════════════════
# NEW Feature D: Punctuation Variance
# ═══════════════════════════════════════════════════════════════════

def compute_punctuation_variance(text: str) -> float:
    """
    Measures irregularity in punctuation usage.

    Counts occurrences of each punctuation character (from string.punctuation),
    then computes the coefficient of variation (CV) of those counts.

    Humans → irregular punctuation (lots of commas, few semicolons,
             occasional exclamation marks) → high CV → high score.
    AI     → consistent, predictable punctuation patterns → low CV
             → low score.

    Uses the same sigmoid normalization as sentence variation.
    Returns 0.0 if no punctuation found.
    """
    # Count each punctuation character in the text
    punct_counts = Counter(ch for ch in text if ch in string.punctuation)

    if not punct_counts:
        return 0.0

    counts = list(punct_counts.values())

    if len(counts) < 2:
        # Only one type of punctuation used → no variance
        return 0.0

    mean = float(np.mean(counts))
    std = float(np.std(counts))

    if mean == 0:
        return 0.0

    cv = std / mean

    # Sigmoid normalization: same approach as sentence variation
    score = 1.0 - math.exp(-2.0 * cv)
    return round(score, 6)


# ═══════════════════════════════════════════════════════════════════
# NEW Feature E: Word Frequency Uniformity Score
# ═══════════════════════════════════════════════════════════════════

def compute_frequency_uniformity(text: str) -> float:
    """
    Detects over-reliance on certain words by measuring how "uniform"
    the word frequency distribution is.

    Uses normalized entropy of word frequencies:
      uniformity = entropy(word_freqs) / log2(vocab_size)

    High uniformity (→ 1.0):
      All words used roughly equally → more uniform → AI-like.
    Low uniformity  (→ 0.0):
      Some words dominate heavily → more natural/human.

    Note: Stopwords are EXCLUDED from this calculation to focus on
    content-bearing words where AI patterns are most visible.

    Returns 0.0 if fewer than 2 unique content words.
    """
    words = _tokenize_words(text)

    # Filter out stopwords to focus on content words
    content_words = [w for w in words if w not in STOPWORDS]

    if len(content_words) < 2:
        return 0.0

    counts = Counter(content_words)
    vocab_size = len(counts)

    if vocab_size < 2:
        return 0.0

    total = sum(counts.values())
    probs = [c / total for c in counts.values()]

    # Shannon entropy
    entropy = -sum(p * math.log2(p) for p in probs if p > 0)

    # Normalize by maximum possible entropy
    max_entropy = math.log2(vocab_size)
    uniformity = entropy / max_entropy if max_entropy > 0 else 0.0

    return round(uniformity, 6)
