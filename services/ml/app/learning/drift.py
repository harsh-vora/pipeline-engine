from __future__ import annotations

from dataclasses import dataclass


_DRIFT_MEAN_THRESHOLD = 10.0
_DRIFT_MIN_SAMPLES = 5


@dataclass(frozen=True)
class DriftResult:
    drift_detected: bool
    severity: float
    mean_error: float
    sample_count: int


def detect_drift(
    errors: list[float],
    mean_threshold: float = _DRIFT_MEAN_THRESHOLD,
    min_samples: int = _DRIFT_MIN_SAMPLES,
) -> DriftResult:
    sample_count = len(errors)
    if sample_count < min_samples:
        return DriftResult(False, 0.0, 0.0, sample_count)
    mean_error = sum(errors) / sample_count
    severity = round(min(abs(mean_error) / mean_threshold, 1.0), 4)
    return DriftResult(
        drift_detected=abs(mean_error) > mean_threshold,
        severity=severity,
        mean_error=round(mean_error, 4),
        sample_count=sample_count,
    )
