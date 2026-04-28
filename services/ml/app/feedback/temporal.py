from __future__ import annotations

from dataclasses import dataclass

from .contracts import FeedbackObservation


WINDOW_WEIGHTS = {
    "5m": 0.1,
    "1h": 0.35,
    "24h": 0.7,
    "7d": 1.0,
}


@dataclass(frozen=True)
class TemporalFeedback:
    item_id: str
    metric: str
    observed_value: float
    timestamp: str
    window: str
    maturity: float


def compute_maturity(observation: FeedbackObservation) -> float:
    return float(WINDOW_WEIGHTS.get(observation.window, 0.5))
