from __future__ import annotations

from typing import Dict, List

from .metrics import aggregate_scores


class AgentEvaluator:
    def __init__(self) -> None:
        ...

    def evaluate(self, response: str, context: List[str], expected_entities: List[str]) -> Dict[str, float]:
        return aggregate_scores(response, context, expected_entities)
