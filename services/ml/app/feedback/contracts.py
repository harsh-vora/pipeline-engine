from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class FeedbackObservation:
    subject_id: str
    item_id: str
    source: str
    metrics: dict[str, float]
    window: str
    predicted: dict[str, float]
    timestamp: str = field(default_factory=utc_now)


@dataclass(frozen=True)
class FeedbackSignal:
    metric: str
    observed_value: float
    expected_value: float
    error: float
    confidence: float
    window: str
    item_id: str
    timestamp: str
    maturity: float
