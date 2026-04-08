"""
scoring.py — Enhanced Suspicion Scoring Module (v2.0)

Combines multiple stylometric features into a single suspicion score
with dynamic feature normalization and weighted combination.

Architecture
────────────
1. Feature Normalization:  Each raw feature is rescaled to [0, 1]
   so no single feature dominates the final score.

2. AI Likelihood (weighted multi-feature combination):
   ai_likelihood =
       w1 * (1 - burstiness_norm)      +   # low burstiness → AI
       w2 * repetition_density          +   # high repetition → AI
       w3 * (1 - sentence_variation)    +   # low variation → AI
       w4 * stopword_ratio_norm         +   # high stopwords → AI
       w5 * frequency_uniformity        +   # high uniformity → AI
       w6 * (1 - perplexity_approx)         # low perplexity → AI

3. Final Suspicion Score:
   final_score =
       0.60 * ai_likelihood             +
       0.20 * (1 - lexical_diversity)   +
       0.20 * (1 - sentence_variation)

4. Risk Classification (widened bands):
   0.00 – 0.40  →  Low
   0.40 – 0.70  →  Medium
   0.70 – 1.00  →  High
"""

from app.utils import clamp


# ═══════════════════════════════════════════════════════════════════
# Feature Normalization Helpers
# ═══════════════════════════════════════════════════════════════════

def _normalize_burstiness(burstiness: float) -> float:
    """
    Normalize raw burstiness (std/mean) into [0, 1].

    Typical burstiness values:
      - AI text:  0.05 – 0.25  (very uniform sentences)
      - Human text: 0.3 – 1.0+ (variable sentences)

    We cap at 1.0 (burstiness ≥ 1.0 is already very bursty).
    """
    return clamp(burstiness, 0.0, 1.0)


def _normalize_stopword_ratio(ratio: float) -> float:
    """
    Normalize stopword ratio relative to the typical English range.

    Typical stopword ratios:
      - English prose: 0.40 – 0.55
      - AI text: often 0.45 – 0.55 (slightly more structured)
      - Human text: 0.35 – 0.50 (more variable)

    We map the observed ratio to [0, 1] using the typical range.
    Values below 0.30 → 0.0,  values above 0.60 → 1.0.
    """
    # Linear scaling within the expected range
    min_ratio = 0.30
    max_ratio = 0.60
    if ratio <= min_ratio:
        return 0.0
    if ratio >= max_ratio:
        return 1.0
    return (ratio - min_ratio) / (max_ratio - min_ratio)


# ═══════════════════════════════════════════════════════════════════
# AI Likelihood — Multi-Feature Weighted Combination
# ═══════════════════════════════════════════════════════════════════

# Feature weights — calibrated so no single feature dominates.
# Total sums to 1.0 for interpretability.
WEIGHTS = {
    "burstiness":          0.20,   # Sentence length uniformity
    "repetition":          0.15,   # Word repetition
    "sentence_variation":  0.20,   # Structural diversity
    "stopword":            0.10,   # Stopword usage pattern
    "frequency_uniformity": 0.20,  # Word frequency distribution
    "perplexity":          0.15,   # Text complexity proxy
}


def compute_ai_likelihood(
    burstiness: float,
    repetition_density: float,
    sentence_variation: float,
    stopword_ratio: float,
    frequency_uniformity: float,
    perplexity_approx: float,
) -> float:
    """
    Estimate how likely the text is AI-generated using a weighted
    combination of all stylometric features.

    Each feature contributes a "suspicion signal":
      - (1 - burstiness_norm)   : low burstiness → uniform → AI
      - repetition_density      : high repetition → AI (already [0,1])
      - (1 - sentence_variation): low variation → uniform → AI
      - stopword_ratio_norm     : high ratio → AI (over-structured)
      - frequency_uniformity    : high uniformity → AI (flat distribution)
      - (1 - perplexity)        : low perplexity → smooth/predictable → AI

    Returns a value in [0, 1].
    """
    # Step 1: Normalize raw features to [0, 1]
    burst_norm = _normalize_burstiness(burstiness)
    stop_norm = _normalize_stopword_ratio(stopword_ratio)

    # Step 2: Compute individual suspicion signals
    # (each signal is high when text looks more AI-like)
    signals = {
        "burstiness":          1.0 - burst_norm,
        "repetition":          clamp(repetition_density),
        "sentence_variation":  1.0 - clamp(sentence_variation),
        "stopword":            stop_norm,
        "frequency_uniformity": clamp(frequency_uniformity),
        "perplexity":          1.0 - clamp(perplexity_approx),
    }

    # Step 3: Weighted sum
    raw = sum(WEIGHTS[key] * signals[key] for key in WEIGHTS)

    return clamp(raw)


# ═══════════════════════════════════════════════════════════════════
# Final Suspicion Score
# ═══════════════════════════════════════════════════════════════════

def compute_suspicion_score(
    ai_likelihood: float,
    lexical_diversity: float,
    sentence_variation: float,
) -> float:
    """
    Final suspicion score combining AI likelihood with lexical and
    structural signals for a more robust overall assessment.

    Formula:
      final = 0.60 * ai_likelihood
            + 0.20 * (1 - lexical_diversity)
            + 0.20 * (1 - sentence_variation)

    The 60/20/20 split gives primary weight to the multi-feature
    AI likelihood while still penalizing low vocabulary diversity
    and uniform sentence structures.

    Returns a value in [0, 1].
    """
    raw = (
        0.60 * ai_likelihood
        + 0.20 * (1.0 - clamp(lexical_diversity))
        + 0.20 * (1.0 - clamp(sentence_variation))
    )
    return clamp(raw)


# ═══════════════════════════════════════════════════════════════════
# Risk Classification — Widened Bands
# ═══════════════════════════════════════════════════════════════════

def get_risk_level(score: float) -> str:
    """
    Map a suspicion score to a risk label.

    Widened ranges for clearer separation:
      Low:    0.00 – 0.40   (human-like text)
      Medium: 0.40 – 0.70   (ambiguous / borderline)
      High:   0.70 – 1.00   (likely AI-generated)
    """
    if score < 0.40:
        return "Low"
    elif score < 0.70:
        return "Medium"
    else:
        return "High"
