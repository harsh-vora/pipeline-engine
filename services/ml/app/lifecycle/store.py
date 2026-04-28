from __future__ import annotations

import copy

from .model import LifecycleSignal


class LifecycleStore:
    def __init__(self) -> None:
        self._history: dict[str, dict[tuple[str, str], list[LifecycleSignal]]] = {}

    def append_lifecycle(self, subject_id: str, signal: LifecycleSignal) -> None:
        subject_history = self._history.setdefault(subject_id, {})
        key = (signal.item_id, signal.metric)
        subject_history.setdefault(key, []).append(copy.deepcopy(signal))

    def latest_signal(self, subject_id: str, item_id: str, metric: str) -> LifecycleSignal | None:
        history = self._history.get(subject_id, {}).get((item_id, metric), [])
        if not history:
            return None
        return copy.deepcopy(history[-1])

    def get_history(self, subject_id: str, item_id: str) -> tuple[LifecycleSignal, ...]:
        subject_history = self._history.get(subject_id, {})
        signals: list[LifecycleSignal] = []
        for (candidate_item_id, _metric), history in subject_history.items():
            if candidate_item_id == item_id:
                signals.extend(history)
        return copy.deepcopy(tuple(signals))
