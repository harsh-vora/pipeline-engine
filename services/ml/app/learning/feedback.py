from __future__ import annotations

from ..feedback.contracts import FeedbackSignal


def aggregate_signal_errors(signals: list[FeedbackSignal]) -> dict[str, float]:
    if not signals:
        return {}
    grouped: dict[str, list[float]] = {}
    for signal in signals:
        grouped.setdefault(signal.metric, []).append(signal.error)
    return {
        metric: sum(values) / len(values)
        for metric, values in grouped.items()
    }
