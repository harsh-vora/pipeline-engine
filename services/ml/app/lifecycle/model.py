from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class LifecyclePhase(StrEnum):
    EARLY = "early"
    STABLE = "stable"
    MATURE = "mature"


@dataclass(frozen=True)
class LifecycleSignal:
    item_id: str
    metric: str
    phase: LifecyclePhase
    phase_confidence: float


def compute_lifecycle_phase(item_id: str, metric: str, maturity: float) -> LifecycleSignal:
    if maturity < 0.33:
        phase = LifecyclePhase.EARLY
    elif maturity < 0.8:
        phase = LifecyclePhase.STABLE
    else:
        phase = LifecyclePhase.MATURE
    return LifecycleSignal(
        item_id=item_id,
        metric=metric,
        phase=phase,
        phase_confidence=round(max(0.0, min(maturity, 1.0)), 4),
    )
