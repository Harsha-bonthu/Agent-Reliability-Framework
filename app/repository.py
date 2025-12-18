from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import List


@dataclass
class RunRecord:
    prompt: str
    response: str
    context: List[str]
    scores: dict
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


class RunStore:
    def __init__(self) -> None:
        self._records: List[RunRecord] = []

    def add(self, record: RunRecord) -> None:
        self._records.append(record)

    def recent(self, limit: int = 20) -> List[RunRecord]:
        return self._records[-limit:]
