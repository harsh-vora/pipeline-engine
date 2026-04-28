from __future__ import annotations


def summarize_errors(errors: list[float]) -> dict[str, float]:
    if not errors:
        return {"count": 0.0, "mean_absolute_error": 0.0, "max_absolute_error": 0.0}
    absolute = [abs(value) for value in errors]
    return {
        "count": float(len(errors)),
        "mean_absolute_error": sum(absolute) / len(absolute),
        "max_absolute_error": max(absolute),
    }
