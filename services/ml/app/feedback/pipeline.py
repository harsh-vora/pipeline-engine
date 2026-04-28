from __future__ import annotations

from typing import Any, Mapping

from ..lifecycle.guards import validate_phase_transition
from ..lifecycle.model import LifecycleSignal, compute_lifecycle_phase
from ..lifecycle.store import LifecycleStore
from .comparator import compute_feedback_signal
from .contracts import FeedbackObservation, FeedbackSignal, utc_now
from .metrics import compute_error_summary
from .normalizer import normalize_feedback
from .revision import FeedbackRevision
from .store import FeedbackStore
from .temporal import TemporalFeedback, compute_maturity


def _parse_observation(raw_payload: Mapping[str, Any]) -> FeedbackObservation:
    subject_id = str(raw_payload.get("subject_id", "")).strip()
    item_id = str(raw_payload.get("item_id", "")).strip()
    source = str(raw_payload.get("source", "manual")).strip() or "manual"
    window = str(raw_payload.get("window", "24h")).strip() or "24h"
    metrics = raw_payload.get("metrics", {})
    predicted = raw_payload.get("predicted", {})
    if not subject_id:
        raise ValueError("subject_id is required.")
    if not item_id:
        raise ValueError("item_id is required.")
    if not isinstance(metrics, dict):
        raise ValueError("metrics must be an object.")
    if not isinstance(predicted, dict):
        raise ValueError("predicted must be an object.")
    return FeedbackObservation(
        subject_id=subject_id,
        item_id=item_id,
        source=source,
        metrics={str(key): float(value) for key, value in metrics.items()},
        window=window,
        predicted={str(key): float(value) for key, value in predicted.items()},
        timestamp=str(raw_payload.get("timestamp") or utc_now()),
    )


def ingest_feedback(
    raw_payload: Mapping[str, Any],
    store: FeedbackStore,
    lifecycle_store: LifecycleStore | None = None,
) -> tuple[FeedbackObservation, tuple[FeedbackSignal, ...]]:
    observation = _parse_observation(raw_payload)
    normalized = normalize_feedback(observation)
    maturity = compute_maturity(observation)
    store.append_observation(observation.subject_id, observation)
    signals: list[FeedbackSignal] = []

    for metric, observed in normalized.items():
        expected = observation.predicted.get(metric, 50.0)
        signal = compute_feedback_signal(
            metric=metric,
            expected=float(expected),
            observed=observed,
            confidence=1.0,
            window=observation.window,
            item_id=observation.item_id,
            timestamp=observation.timestamp,
            maturity=maturity,
        )
        previous = next(
            (
                item
                for item in reversed(store.get_signals(observation.subject_id))
                if item.item_id == observation.item_id and item.metric == metric
            ),
            None,
        )
        if previous is not None:
            store.append_revision(
                observation.subject_id,
                FeedbackRevision(
                    item_id=observation.item_id,
                    metric=metric,
                    previous_value=previous.observed_value,
                    new_value=signal.observed_value,
                    delta=round(signal.observed_value - previous.observed_value, 6),
                    timestamp=signal.timestamp,
                ),
            )
        store.append_signal(observation.subject_id, signal)
        store.append_temporal(
            observation.subject_id,
            TemporalFeedback(
                item_id=observation.item_id,
                metric=metric,
                observed_value=signal.observed_value,
                timestamp=signal.timestamp,
                window=signal.window,
                maturity=signal.maturity,
            ),
        )
        if lifecycle_store is not None:
            next_signal = compute_lifecycle_phase(signal.item_id, metric, signal.maturity)
            previous_signal = lifecycle_store.latest_signal(observation.subject_id, observation.item_id, metric)
            if previous_signal is not None and not validate_phase_transition(previous_signal.phase, next_signal.phase):
                next_signal = LifecycleSignal(
                    item_id=observation.item_id,
                    metric=metric,
                    phase=previous_signal.phase,
                    phase_confidence=previous_signal.phase_confidence,
                )
            lifecycle_store.append_lifecycle(observation.subject_id, next_signal)
        signals.append(signal)

    store.set_quality_summary(observation.subject_id, compute_error_summary(signals))
    return observation, tuple(signals)
