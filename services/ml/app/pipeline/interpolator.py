from __future__ import annotations


def interpolate_scores(
    scores: dict[str, float],
    adjustments: dict[str, float] | None = None,
) -> dict[str, float]:
    if not adjustments:
        return dict(scores)
    blended = dict(scores)
    for metric, value in adjustments.items():
        blended[metric] = round((blended.get(metric, 0.0) + float(value)) / 2.0, 6)
    return blended
