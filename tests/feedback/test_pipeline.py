from __future__ import annotations

import unittest

from services.ml.app.feedback.pipeline import ingest_feedback
from services.ml.app.feedback.store import FeedbackStore
from services.ml.app.lifecycle.store import LifecycleStore


class FeedbackPipelineTests(unittest.TestCase):
    def test_ingest_feedback_produces_signals_and_summary(self) -> None:
        store = FeedbackStore()
        lifecycle_store = LifecycleStore()
        observation, signals = ingest_feedback(
            {
                "subject_id": "subject-1",
                "item_id": "item-1",
                "source": "manual",
                "metrics": {"engagement": 0.6, "quality": 80.0},
                "predicted": {"engagement": 55.0, "quality": 70.0},
                "window": "24h",
                "timestamp": "2026-01-01T00:00:00+00:00",
            },
            store,
            lifecycle_store,
        )
        self.assertEqual(observation.subject_id, "subject-1")
        self.assertEqual(len(signals), 2)
        summary = store.get_quality_summary("subject-1")
        self.assertIsNotNone(summary)
        assert summary is not None
        self.assertGreaterEqual(summary.mean_absolute_error, 0.0)
        history = lifecycle_store.get_history("subject-1", "item-1")
        self.assertEqual(len(history), 2)


if __name__ == "__main__":
    unittest.main()
