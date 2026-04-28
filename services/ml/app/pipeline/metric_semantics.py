from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MetricSpec:
    name: str
    lower_is_better: bool = False


DEFAULT_METRICS = {
    "score": MetricSpec("score"),
    "quality": MetricSpec("quality"),
    "latency": MetricSpec("latency", lower_is_better=True),
}
