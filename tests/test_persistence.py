from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from core.job_state import JobStatus, create_job, transition_job
from core.persistence import PersistenceStore


class PersistenceTests(unittest.IsolatedAsyncioTestCase):
    async def test_persistence_survives_reload(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            state_path = Path(tmpdir) / "state.json"
            store = PersistenceStore(state_path)
            await store.initialize()

            job, event = create_job("noop", {})
            await store.create_job(job, event)
            running = transition_job(job, JobStatus.RUNNING, "job started")
            await store.record_transition(job, running)

            reloaded = PersistenceStore(state_path)
            loaded_job = await reloaded.get_job(job.job_id)
            loaded_events = await reloaded.list_events(job.job_id)

            self.assertIsNotNone(loaded_job)
            assert loaded_job is not None
            self.assertEqual(loaded_job.status, JobStatus.RUNNING)
            self.assertEqual([item.sequence for item in loaded_events], [1, 2])


if __name__ == "__main__":
    unittest.main()
