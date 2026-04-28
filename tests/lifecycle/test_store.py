from __future__ import annotations

import unittest

from services.ml.app.lifecycle.guards import validate_phase_transition
from services.ml.app.lifecycle.model import LifecyclePhase, compute_lifecycle_phase
from services.ml.app.lifecycle.store import LifecycleStore


class LifecycleStoreTests(unittest.TestCase):
    def test_store_tracks_subject_history(self) -> None:
        store = LifecycleStore()
        signal = compute_lifecycle_phase("item-1", "engagement", 0.9)
        store.append_lifecycle("subject-1", signal)
        loaded = store.latest_signal("subject-1", "item-1", "engagement")
        self.assertIsNotNone(loaded)
        assert loaded is not None
        self.assertEqual(loaded.phase, LifecyclePhase.MATURE)

    def test_phase_transition_is_monotonic(self) -> None:
        self.assertTrue(validate_phase_transition(LifecyclePhase.EARLY, LifecyclePhase.STABLE))
        self.assertFalse(validate_phase_transition(LifecyclePhase.MATURE, LifecyclePhase.EARLY))


if __name__ == "__main__":
    unittest.main()
