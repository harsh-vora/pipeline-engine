from __future__ import annotations

from .contracts import FeedbackSignal


def compute_feedback_signal(
    *,
    metric: str,
    expected: float,
    observed: float,
    confidence: float,
    window: str,
    item_id: str,
    timestamp: str,
    maturity: float,
) -> FeedbackSignal:
    return FeedbackSignal(
        metric=metric,
        observed_value=observed,
        expected_value=expected,
        error=round(observed - expected, 6),
        confidence=round(max(0.0, min(confidence, 1.0)), 4),
        window=window,
        item_id=item_id,
        timestamp=timestamp,
        maturity=round(max(0.0, min(maturity, 1.0)), 4),
    )
