from __future__ import annotations

from dataclasses import dataclass

from .contracts import FeedbackSignal


@dataclass(frozen=True)
class ErrorSummary:
    mean_absolute_error: float
    error_variance: float


def compute_error_summary(signals: list[FeedbackSignal]) -> ErrorSummary:
    if not signals:
        return ErrorSummary(mean_absolute_error=0.0, error_variance=0.0)
    absolute_errors = [abs(signal.error) for signal in signals]
    mean_absolute_error = sum(absolute_errors) / len(absolute_errors)
    variance = sum((value - mean_absolute_error) ** 2 for value in absolute_errors) / len(absolute_errors)
    return ErrorSummary(
        mean_absolute_error=round(mean_absolute_error, 6),
        error_variance=round(variance, 6),
    )
