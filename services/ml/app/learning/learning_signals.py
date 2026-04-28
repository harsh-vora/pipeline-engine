from __future__ import annotations

from ..feedback.contracts import FeedbackSignal


def build_learning_snapshot(signals: list[FeedbackSignal]) -> dict[str, float]:
    if not signals:
        return {"signal_count": 0.0, "mean_confidence": 0.0}
    return {
        "signal_count": float(len(signals)),
        "mean_confidence": sum(signal.confidence for signal in signals) / len(signals),
    }
