from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FeedbackRevision:
    item_id: str
    metric: str
    previous_value: float
    new_value: float
    delta: float
    timestamp: str
