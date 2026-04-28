from __future__ import annotations


def validate_metrics(metrics: dict[str, float]) -> dict[str, float]:
    return {str(key): float(value) for key, value in metrics.items()}
