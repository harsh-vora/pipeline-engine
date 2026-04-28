from __future__ import annotations

from dataclasses import dataclass

from .evaluator import EvaluationResult


@dataclass(frozen=True)
class PromotionDecision:
    promote: bool
    reason: str


def recommend_promotion(result: EvaluationResult, minimum_confidence: float = 0.6) -> PromotionDecision:
    if result.approved and result.confidence >= minimum_confidence:
        return PromotionDecision(promote=True, reason="candidate approved")
    return PromotionDecision(promote=False, reason="candidate below threshold")
