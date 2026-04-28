from __future__ import annotations

from dataclasses import dataclass


_CORRELATION_IMPROVE_MIN = 0.01
_ERROR_REDUCE_MIN = 0.01
_MAX_VARIANCE_INCREASE = 0.5
_CONFIDENCE_THRESHOLD = 0.6


@dataclass(frozen=True)
class EvaluationResult:
    approved: bool
    confidence: float
    correlation_improved: bool
    error_reduced: bool
    variance_ok: bool


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _variance(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    mean_value = _mean(values)
    return sum((value - mean_value) ** 2 for value in values) / len(values)


def evaluate_candidate(
    baseline_errors: list[float],
    candidate_errors: list[float],
    baseline_correlations: dict[str, float],
    candidate_correlations: dict[str, float],
) -> EvaluationResult:
    if not baseline_errors or not candidate_errors:
        return EvaluationResult(False, 0.0, False, False, False)

    baseline_mean_error = abs(_mean(baseline_errors))
    candidate_mean_error = abs(_mean(candidate_errors))
    error_reduced = (baseline_mean_error - candidate_mean_error) >= _ERROR_REDUCE_MIN

    baseline_correlation = sum(abs(value) for value in baseline_correlations.values())
    candidate_correlation = sum(abs(value) for value in candidate_correlations.values())
    correlation_improved = (candidate_correlation - baseline_correlation) >= _CORRELATION_IMPROVE_MIN

    variance_ok = (_variance(candidate_errors) - _variance(baseline_errors)) <= _MAX_VARIANCE_INCREASE

    confidence = 0.0
    if correlation_improved:
        confidence += 0.4
    if error_reduced:
        confidence += 0.4
    if variance_ok:
        confidence += 0.2

    approved = correlation_improved and error_reduced and variance_ok and confidence >= _CONFIDENCE_THRESHOLD
    return EvaluationResult(
        approved=approved,
        confidence=round(confidence, 4),
        correlation_improved=correlation_improved,
        error_reduced=error_reduced,
        variance_ok=variance_ok,
    )
