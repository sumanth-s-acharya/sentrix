"""
analyzer.py
Sentiment analysis engine built entirely from scratch.
No external NLP libraries — only Python standard library + lexicon.py.

Algorithm:
  1. Tokenise and normalise text
  2. Detect negation windows (next 3 tokens after a negation word)
  3. Look up sentiment scores from lexicon, apply negation/intensifier modifiers
  4. Sentence-level scoring -> document-level aggregation
  5. Confidence derived from score magnitude and cross-sentence consistency
  6. Aspect analysis via keyword proximity to sentiment tokens
  7. Key phrase extraction using sentiment-weighted token grouping
"""

import re
import math
from collections import defaultdict
from typing import Optional

from lexicon import (
    POSITIVE, NEGATIVE, INTENSIFIERS, DIMINISHERS,
    NEGATIONS, ASPECT_KEYWORDS,
)

SENTIMENT_LEXICON: dict = {**POSITIVE, **NEGATIVE}

# ── Contractions ───────────────────────────────────────────────────────────
_CONTRACTIONS = {
    "can't": "cannot", "won't": "will not", "n't": " not",
    "i'm": "i am", "it's": "it is", "that's": "that is",
    "didn't": "did not", "doesn't": "does not", "don't": "do not",
    "isn't": "is not", "aren't": "are not", "wasn't": "was not",
    "weren't": "were not", "haven't": "have not", "hasn't": "has not",
    "hadn't": "had not", "wouldn't": "would not", "couldn't": "could not",
    "shouldn't": "should not",
}

_STOPWORDS = {
    "the","a","an","and","or","but","in","on","at","to","for","of","with",
    "is","are","was","were","be","been","being","have","has","had","do",
    "does","did","will","would","could","should","may","might","shall",
    "it","its","this","that","these","those","i","you","he","she","we",
    "they","my","your","his","her","our","their","me","him","us","them",
    "what","which","who","whom","how","when","where","why","all","each",
    "from","by","about","up","out","as","if","so","then","than","just",
    "also","even","can","get","got","very","quite","really","more","most",
}


def _expand_contractions(text: str) -> str:
    text = text.lower()
    for k, v in _CONTRACTIONS.items():
        text = text.replace(k, v)
    return text


def _tokenise(text: str) -> list:
    text = _expand_contractions(text)
    return re.findall(r"[a-z]+(?:-[a-z]+)*", text)


def _split_sentences(text: str) -> list:
    return [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]


def _score_tokens(tokens: list) -> list:
    """
    Return list of (token, score) pairs applying:
      negation windows, intensifiers, diminishers, bigram matching.
    """
    scored = []
    negation_remaining = 0
    next_modifier = 1.0

    i = 0
    while i < len(tokens):
        tok = tokens[i]
        bigram = f"{tok} {tokens[i+1]}" if i + 1 < len(tokens) else ""

        # Two-word modifier check
        if bigram in DIMINISHERS:
            next_modifier *= DIMINISHERS[bigram]
            i += 2
            continue
        if bigram in INTENSIFIERS:
            next_modifier *= INTENSIFIERS[bigram]
            i += 2
            continue

        # Negation
        if tok in NEGATIONS:
            negation_remaining = 3
            scored.append((tok, 0.0))
            i += 1
            continue

        # Single-word modifier
        if tok in INTENSIFIERS:
            next_modifier *= INTENSIFIERS[tok]
            i += 1
            continue
        if tok in DIMINISHERS:
            next_modifier *= DIMINISHERS[tok]
            i += 1
            continue

        # Sentiment lookup (bigram preferred)
        score = 0.0
        if bigram and bigram in SENTIMENT_LEXICON:
            score = SENTIMENT_LEXICON[bigram]
            i += 1  # consume extra token
        elif tok in SENTIMENT_LEXICON:
            score = SENTIMENT_LEXICON[tok]

        if score != 0.0:
            score *= next_modifier
            if negation_remaining > 0:
                score *= -0.8
            scored.append((tok, round(score, 4)))
        else:
            scored.append((tok, 0.0))

        next_modifier = 1.0
        if negation_remaining > 0:
            negation_remaining -= 1
        i += 1

    return scored


def _sentence_score(sentence: str) -> float:
    tokens = _tokenise(sentence)
    if not tokens:
        return 0.0
    scores = [s for _, s in _score_tokens(tokens) if s != 0.0]
    if not scores:
        return 0.0
    return max(-1.0, min(1.0, sum(scores) / len(scores)))


def _classify(score: float) -> str:
    if score >= 0.05:
        return "positive"
    if score <= -0.05:
        return "negative"
    return "neutral"


def _confidence(score: float, sentence_scores: list) -> int:
    magnitude = min(abs(score) / 0.6, 1.0)
    if len(sentence_scores) > 1:
        mean = sum(sentence_scores) / len(sentence_scores)
        variance = sum((s - mean) ** 2 for s in sentence_scores) / len(sentence_scores)
        consistency = max(0.0, 1.0 - math.sqrt(variance) * 2)
    else:
        consistency = 0.7
    raw = magnitude * 0.65 + consistency * 0.35
    return round(45 + raw * 53)


def _extract_key_phrases(text: str, max_phrases: int = 4) -> list:
    tokens = _tokenise(text)
    scored = _score_tokens(tokens)

    candidates = []
    for i, (tok, score) in enumerate(scored):
        if abs(score) < 0.05:
            continue
        left = [scored[i-1][0]] if i > 0 and scored[i-1][0] not in _STOPWORDS and len(scored[i-1][0]) > 2 else []
        right = [scored[i+1][0]] if i + 1 < len(scored) and scored[i+1][0] not in _STOPWORDS and len(scored[i+1][0]) > 2 else []
        if left:
            candidates.append((f"{left[0]} {tok}", score))
        if right:
            candidates.append((f"{tok} {right[0]}", score))
        candidates.append((tok, score))

    seen: set = set()
    ranked = []
    for phrase, score in sorted(candidates, key=lambda x: -abs(x[1])):
        words = set(phrase.split())
        if words & seen:
            continue
        seen |= words
        ranked.append(phrase)
        if len(ranked) >= max_phrases:
            break

    return ranked


def _analyze_aspects(text: str) -> dict:
    tokens = _tokenise(text)
    scored = _score_tokens(tokens)
    score_map = {i: s for i, (_, s) in enumerate(scored)}
    token_words = [t for t, _ in scored]

    aspects = {"quality": None, "value": None, "service": None, "delivery": None}

    for aspect, keywords in ASPECT_KEYWORDS.items():
        for i, tok in enumerate(token_words):
            matched = tok in keywords
            if not matched and i + 1 < len(token_words):
                matched = f"{tok} {token_words[i+1]}" in keywords
            if matched:
                window = range(max(0, i - 4), min(len(token_words), i + 5))
                scores = [score_map[j] for j in window if score_map.get(j, 0.0) != 0.0]
                if scores:
                    aspects[aspect] = _classify(sum(scores) / len(scores))
                    break

    return aspects


def _generate_summary(sentiment: str, score: float, key_phrases: list) -> str:
    strength = (
        "strongly" if abs(score) > 0.5 else
        "moderately" if abs(score) > 0.2 else
        "slightly"
    )
    base = {
        "positive": f"This review is {strength} positive",
        "negative": f"This review is {strength} negative",
        "neutral": "This review is largely neutral",
    }[sentiment]
    if key_phrases:
        phrases = ", ".join(f'"{p}"' for p in key_phrases[:2])
        return f"{base}, driven by language around {phrases}."
    return f"{base} based on overall tone."


# ── Public API ─────────────────────────────────────────────────────────────

def analyze_review(text: str) -> dict:
    """
    Analyze a single product review text.
    Returns: sentiment, confidence, score, summary, keyPhrases, aspects
    """
    sentences = _split_sentences(text)
    sentence_scores = [_sentence_score(s) for s in sentences]
    overall = sum(sentence_scores) / len(sentence_scores) if sentence_scores else 0.0

    sentiment = _classify(overall)
    confidence = _confidence(overall, sentence_scores)
    key_phrases = _extract_key_phrases(text)
    aspects = _analyze_aspects(text)
    summary = _generate_summary(sentiment, overall, key_phrases)

    return {
        "sentiment": sentiment,
        "confidence": confidence,
        "score": round(overall, 4),
        "summary": summary,
        "keyPhrases": key_phrases,
        "aspects": aspects,
    }


def analyze_batch(reviews: list) -> list:
    """Analyze multiple reviews and return a result list with original text."""
    results = []
    for text in reviews:
        text = text.strip()
        if not text:
            continue
        try:
            result = analyze_review(text)
            result["text"] = text
            result["error"] = None
        except Exception as exc:
            result = {
                "text": text, "sentiment": "neutral", "confidence": 0,
                "score": 0.0, "summary": "Analysis failed.",
                "keyPhrases": [], "aspects": {}, "error": str(exc),
            }
        results.append(result)
    return results
