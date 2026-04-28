from __future__ import annotations

from collections import defaultdict
from statistics import fmean


class VersionEvaluator:
    def evaluate(self, samples: list[dict[str, float | str]]) -> dict:
        grouped: dict[str, list[float]] = defaultdict(list)
        for sample in samples:
            version = str(sample["version"])
            grouped[version].append(float(sample["score"]))
        if not grouped:
            return {"winner": None, "scores": {}}
        scores = {name: fmean(values) for name, values in grouped.items()}
        winner = max(scores, key=scores.get)
        return {"winner": winner, "scores": scores}
