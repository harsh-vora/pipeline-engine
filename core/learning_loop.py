from __future__ import annotations

from dataclasses import dataclass
from statistics import fmean


@dataclass(slots=True)
class FeedbackSignal:
    version: str
    observed: float
    predicted: float


class FeedbackTracker:
    def __init__(self) -> None:
        self._signals: list[FeedbackSignal] = []

    def record(self, signal: FeedbackSignal) -> None:
        self._signals.append(signal)

    def drift_report(self) -> dict[str, float]:
        if not self._signals:
            return {"count": 0.0, "mean_error": 0.0}
        errors = [abs(item.observed - item.predicted) for item in self._signals]
        return {"count": float(len(errors)), "mean_error": fmean(errors)}
