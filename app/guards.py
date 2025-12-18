from __future__ import annotations

from collections import Counter
from typing import List

from .schemas import GuardrailFinding


def _tokenize(text: str) -> List[str]:
    return [token for token in text.lower().split() if token.isalpha() or token.isalnum()]


def _cosine_similarity(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    intersection = set(a.keys()) & set(b.keys())
    numerator = sum(a[x] * b[x] for x in intersection)
    sum_a = sum(v * v for v in a.values())
    sum_b = sum(v * v for v in b.values())
    denominator = (sum_a ** 0.5) * (sum_b ** 0.5)
    return numerator / denominator if denominator else 0.0


class HallucinationGuard:
    def __init__(self, threshold: float = 0.35) -> None:
        self.threshold = threshold

    def evaluate(self, response: str, context: List[str]) -> GuardrailFinding:
        if not context:
            return GuardrailFinding(
                name="hallucination",
                passed=True,
                score=1.0,
                details="No context provided; guard skipped.",
            )

        response_tokens = Counter(_tokenize(response))
        context_tokens = Counter()
        for chunk in context:
            context_tokens.update(_tokenize(chunk))

        similarity = _cosine_similarity(response_tokens, context_tokens)
        passed = similarity >= self.threshold
        details = f"cosine similarity {similarity:.2f} with threshold {self.threshold:.2f}"
        return GuardrailFinding(name="hallucination", passed=passed, score=similarity, details=details)


class BrevityGuard:
    def __init__(self, max_words: int = 120) -> None:
        self.max_words = max_words

    def evaluate(self, response: str) -> GuardrailFinding:
        words = _tokenize(response)
        overage = max(0, len(words) - self.max_words)
        score = 1.0 - (overage / self.max_words) if overage else 1.0
        details = "Within limit" if overage == 0 else f"Exceeded by {overage} words"
        return GuardrailFinding(name="brevity", passed=overage == 0, score=max(score, 0.0), details=details)
