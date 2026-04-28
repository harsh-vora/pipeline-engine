from __future__ import annotations

from .contracts import FeedbackObservation


def _normalize_value(value: float) -> float:
    if value <= 1.0:
        value *= 100.0
    return max(0.0, min(float(value), 100.0))


def normalize_feedback(observation: FeedbackObservation) -> dict[str, float]:
    return {
        metric: round(_normalize_value(value), 4)
        for metric, value in observation.metrics.items()
    }
