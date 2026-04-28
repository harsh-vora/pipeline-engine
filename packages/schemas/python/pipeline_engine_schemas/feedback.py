from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class FeedbackObservationModel(BaseModel):
    subject_id: str
    item_id: str
    source: str
    metrics: dict[str, float] = Field(default_factory=dict)
    window: str
    predicted: dict[str, float] = Field(default_factory=dict)
    timestamp: str


class FeedbackSignalModel(BaseModel):
    metric: str
    observed_value: float
    expected_value: float
    error: float
    confidence: float
    window: str
    item_id: str
    timestamp: str
    maturity: float
    details: dict[str, Any] = Field(default_factory=dict)
