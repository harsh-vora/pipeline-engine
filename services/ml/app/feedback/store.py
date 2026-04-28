from __future__ import annotations

import copy
from dataclasses import dataclass, field

from .contracts import FeedbackObservation, FeedbackSignal
from .metrics import ErrorSummary
from .revision import FeedbackRevision
from .temporal import TemporalFeedback


@dataclass
class SubjectFeedbackState:
    observations: list[FeedbackObservation] = field(default_factory=list)
    signals: list[FeedbackSignal] = field(default_factory=list)
    temporal_feedback: list[TemporalFeedback] = field(default_factory=list)
    revisions: list[FeedbackRevision] = field(default_factory=list)
    quality_summary: ErrorSummary | None = None


class FeedbackStore:
    def __init__(self) -> None:
        self._data: dict[str, SubjectFeedbackState] = {}

    def _subject(self, subject_id: str) -> SubjectFeedbackState:
        return self._data.setdefault(subject_id, SubjectFeedbackState())

    def append_observation(self, subject_id: str, observation: FeedbackObservation) -> None:
        self._subject(subject_id).observations.append(copy.deepcopy(observation))

    def append_signal(self, subject_id: str, signal: FeedbackSignal) -> None:
        self._subject(subject_id).signals.append(copy.deepcopy(signal))

    def append_temporal(self, subject_id: str, item: TemporalFeedback) -> None:
        self._subject(subject_id).temporal_feedback.append(copy.deepcopy(item))

    def append_revision(self, subject_id: str, item: FeedbackRevision) -> None:
        self._subject(subject_id).revisions.append(copy.deepcopy(item))

    def set_quality_summary(self, subject_id: str, summary: ErrorSummary) -> None:
        self._subject(subject_id).quality_summary = copy.deepcopy(summary)

    def get_observations(self, subject_id: str) -> tuple[FeedbackObservation, ...]:
        return copy.deepcopy(tuple(self._subject(subject_id).observations))

    def get_signals(self, subject_id: str) -> tuple[FeedbackSignal, ...]:
        return copy.deepcopy(tuple(self._subject(subject_id).signals))

    def get_quality_summary(self, subject_id: str) -> ErrorSummary | None:
        return copy.deepcopy(self._subject(subject_id).quality_summary)
