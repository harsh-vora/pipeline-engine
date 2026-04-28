from __future__ import annotations

from collections import defaultdict


def benchmark_versions(samples: list[dict[str, float | str]]) -> dict[str, float]:
    grouped: dict[str, list[float]] = defaultdict(list)
    for sample in samples:
        grouped[str(sample["version"])].append(float(sample["score"]))
    return {
        version: sum(values) / len(values)
        for version, values in grouped.items()
        if values
    }
