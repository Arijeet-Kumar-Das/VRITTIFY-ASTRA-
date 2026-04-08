"""
main.py — FastAPI entry point for the ASTRA Mini backend.

Endpoints
---------
POST /analyze       Analyze text and return stylometric + suspicion data.
GET  /sample-text   Return a preloaded AI-like sample for quick testing.
GET  /health        Health check.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from app.stylometry import (
    compute_sentence_lengths,
    compute_burstiness,
    compute_repetition_density,
    compute_lexical_diversity,
    compute_sentence_variation_score,
    compute_perplexity_approx,
    compute_stopword_ratio,
    compute_punctuation_variance,
    compute_frequency_uniformity,
)
from app.scoring import compute_ai_likelihood, compute_suspicion_score, get_risk_level
from app.utils import clean_text, SAMPLE_TEXT

# ──────────────────────────────────────────────
# App initialization
# ──────────────────────────────────────────────
app = FastAPI(
    title="ASTRA Mini API",
    description="AI-generated assignment detection via Stylometry & Suspicion Scoring",
    version="2.0.0",
)

# Enable CORS so the React frontend can reach the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Allow all origins for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ──────────────────────────────────────────────
# Request / Response models
# ──────────────────────────────────────────────
class AnalyzeRequest(BaseModel):
    text: str


class AnalyzeResponse(BaseModel):
    # ── Core scores (backward compatible) ──
    ai_likelihood: float
    burstiness: float
    repetition_density: float
    lexical_diversity: float
    suspicion_score: float
    risk_level: str

    # ── New v2.0 metrics ──
    sentence_variation_score: float
    stopword_ratio: float
    punctuation_variance: float
    perplexity_approx: float
    frequency_uniformity: float


# ──────────────────────────────────────────────
# Endpoints
# ──────────────────────────────────────────────
@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_text(payload: AnalyzeRequest):
    """Analyze a block of text and return stylometric scores."""
    raw = payload.text.strip()

    # Validate input
    if not raw:
        raise HTTPException(status_code=400, detail="Text must not be empty.")

    text = clean_text(raw)

    # ── Stylometric Feature Extraction ──
    sentence_lengths = compute_sentence_lengths(text)
    _, _, burstiness = compute_burstiness(sentence_lengths)
    repetition_density = compute_repetition_density(text)
    lexical_diversity = compute_lexical_diversity(text)

    # New v2.0 features
    sentence_variation = compute_sentence_variation_score(sentence_lengths)
    perplexity_approx = compute_perplexity_approx(text)
    stopword_ratio = compute_stopword_ratio(text)
    punctuation_variance = compute_punctuation_variance(text)
    frequency_uniformity = compute_frequency_uniformity(text)

    # ── Scoring (enhanced multi-feature) ──
    ai_likelihood = compute_ai_likelihood(
        burstiness=burstiness,
        repetition_density=repetition_density,
        sentence_variation=sentence_variation,
        stopword_ratio=stopword_ratio,
        frequency_uniformity=frequency_uniformity,
        perplexity_approx=perplexity_approx,
    )
    suspicion_score = compute_suspicion_score(
        ai_likelihood=ai_likelihood,
        lexical_diversity=lexical_diversity,
        sentence_variation=sentence_variation,
    )
    risk_level = get_risk_level(suspicion_score)

    return AnalyzeResponse(
        # Core (backward compatible)
        ai_likelihood=round(ai_likelihood, 4),
        burstiness=round(burstiness, 4),
        repetition_density=round(repetition_density, 4),
        lexical_diversity=round(lexical_diversity, 4),
        suspicion_score=round(suspicion_score, 4),
        risk_level=risk_level,
        # New v2.0 metrics
        sentence_variation_score=round(sentence_variation, 4),
        stopword_ratio=round(stopword_ratio, 4),
        punctuation_variance=round(punctuation_variance, 4),
        perplexity_approx=round(perplexity_approx, 4),
        frequency_uniformity=round(frequency_uniformity, 4),
    )


@app.get("/sample-text")
async def sample_text():
    """Return a pre-loaded AI-like sample text for demo purposes."""
    return {"text": SAMPLE_TEXT}


@app.get("/health")
async def health():
    """Simple health check."""
    return {"status": "ok"}
