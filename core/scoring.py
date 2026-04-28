from __future__ import annotations

from typing import Protocol


class ScoringEngine(Protocol):
    def score(
        self,
        signals: dict[str, float],
        context: dict | None = None,
    ) -> dict:
        ...


class AverageScoringEngine:
    def score(self, signals: dict[str, float], context: dict | None = None) -> dict:
        _ = context
        if not signals:
            return {"score": 0.0}
        return {"score": sum(signals.values()) / len(signals)}
