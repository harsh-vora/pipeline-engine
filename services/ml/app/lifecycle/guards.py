from __future__ import annotations

from .model import LifecyclePhase


def validate_phase_transition(previous: LifecyclePhase, current: LifecyclePhase) -> bool:
    order = {
        LifecyclePhase.EARLY: 0,
        LifecyclePhase.STABLE: 1,
        LifecyclePhase.MATURE: 2,
    }
    return order[current] >= order[previous]
