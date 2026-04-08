"""
utils.py — Utility helpers for the ASTRA Mini backend.

Provides text cleaning, clamping, and sample text for demo purposes.
"""

import re


def clean_text(text: str) -> str:
    """
    Normalize whitespace and strip leading/trailing spaces.
    Removes extra spaces, tabs, and newline characters.
    """
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clamp(value: float, min_val: float = 0.0, max_val: float = 1.0) -> float:
    """Clamp a value between min_val and max_val."""
    return max(min_val, min(max_val, value))


# A realistic AI-generated sample for quick demo testing
SAMPLE_TEXT = (
    "Artificial intelligence has fundamentally transformed the landscape of modern technology. "
    "Machine learning algorithms process vast amounts of data to identify patterns and make predictions. "
    "Natural language processing enables computers to understand and generate human language with remarkable accuracy. "
    "Deep learning architectures, particularly transformer models, have achieved unprecedented performance across numerous benchmarks. "
    "The integration of AI into everyday applications continues to accelerate at an exponential pace. "
    "Furthermore, the ethical implications of artificial intelligence deployment require careful consideration and robust governance frameworks. "
    "Researchers are actively investigating methods to ensure fairness, transparency, and accountability in AI systems. "
    "The convergence of computational power and algorithmic innovation promises to unlock new frontiers in scientific discovery and societal progress."
)
