from __future__ import annotations

from typing import Any

from core.optimization import VersionEvaluator
from core.scoring import AverageScoringEngine

from ..learning.metric_validation import validate_metrics
from .benchmark import benchmark_versions
from .interpolator import interpolate_scores


def execute_job(job_type: str, payload: dict[str, Any]) -> dict[str, Any]:
    if job_type == "noop":
        return {"ok": True}
    if job_type == "score":
        signals = payload.get("signals", {})
        if not isinstance(signals, dict):
            raise ValueError("score jobs require a signals object.")
        normalized = validate_metrics(signals)
        context = payload.get("context")
        if context is not None and not isinstance(context, dict):
            raise ValueError("context must be an object when provided.")
        engine = AverageScoringEngine()
        base = engine.score(normalized, context)
        adjustments = payload.get("adjustments")
        if adjustments is not None and not isinstance(adjustments, dict):
            raise ValueError("adjustments must be an object when provided.")
        blended = interpolate_scores(normalized, adjustments)
        return {
            "score": base["score"],
            "signal_count": len(normalized),
            "blended_signals": blended,
        }
    if job_type == "evaluate":
        candidates = payload.get("candidates", [])
        if not isinstance(candidates, list):
            raise ValueError("evaluate jobs require a candidates list.")
        evaluator = VersionEvaluator()
        return {
            "evaluation": evaluator.evaluate(candidates),
            "benchmark": benchmark_versions(candidates),
        }
    raise ValueError(f"Unsupported job_type '{job_type}'.")
