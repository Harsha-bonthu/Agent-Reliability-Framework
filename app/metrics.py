from __future__ import annotations

from collections import Counter
from typing import Dict, List

from .guards import _tokenize


def coverage_score(response: str, expected_entities: List[str]) -> float:
    if not expected_entities:
        return 1.0
    tokens = set(_tokenize(response))
    hits = sum(1 for ent in expected_entities if ent.lower() in tokens)
    return hits / len(expected_entities)


def context_precision(response: str, context: List[str]) -> float:
    if not context:
        return 1.0
    response_tokens = set(_tokenize(response))
    context_tokens = set()
    for chunk in context:
        context_tokens.update(_tokenize(chunk))
    if not response_tokens:
        return 0.0
    overlap = response_tokens & context_tokens
    return len(overlap) / len(response_tokens)


def brevity_penalty(response: str, max_words: int = 120) -> float:
    length = len(_tokenize(response))
    if length <= max_words:
        return 1.0
    over = length - max_words
    return max(0.0, 1.0 - over / max_words)


def aggregate_scores(response: str, context: List[str], expected_entities: List[str]) -> Dict[str, float]:
    return {
        "coverage": coverage_score(response, expected_entities),
        "context_precision": context_precision(response, context),
        "brevity": brevity_penalty(response),
    }
