from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from core.events import EventBroker
from core.job_state import JobStatus, create_job
from core.persistence import PersistenceStore
from core.queue import JSONQueue
from core.scoring import ScoringEngine
from core.worker import PipelineWorker


class FailingScoringEngine(ScoringEngine):
    def __init__(self, failures: int) -> None:
        self._failures = failures

    def score(self, signals: dict[str, float], context: dict | None = None) -> dict:
        _ = signals
        _ = context
        if self._failures > 0:
            self._failures -= 1
            raise RuntimeError("score failure")
        return {"score": 5.0}


class WorkerTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        root = Path(self.tmpdir.name)
        self.store = PersistenceStore(root / "state.json")
        self.queue = JSONQueue(root / "queue.json")
        self.broker = EventBroker()
        await self.store.initialize()

    async def asyncTearDown(self) -> None:
        self.tmpdir.cleanup()

    async def _create_job(self, *, max_attempts: int = 3) -> str:
        job, event = create_job("score", {"signals": {"a": 2, "b": 4}}, max_attempts=max_attempts)
        await self.store.create_job(job, event)
        await self.queue.enqueue(job.job_id)
        return job.job_id

    async def test_worker_completes_job(self) -> None:
        job_id = await self._create_job()
        worker = PipelineWorker(
            queue=self.queue,
            store=self.store,
            broker=self.broker,
        )
        await worker.run_until_idle()
        job = await self.store.get_job(job_id)
        self.assertIsNotNone(job)
        assert job is not None
        self.assertEqual(job.status, JobStatus.COMPLETED)
        self.assertEqual(job.result, {"score": 3.0})

    async def test_worker_retries_failed_job(self) -> None:
        job_id = await self._create_job(max_attempts=3)
        worker = PipelineWorker(
            queue=self.queue,
            store=self.store,
            broker=self.broker,
            scoring_engine=FailingScoringEngine(failures=1),
        )
        await worker.run_until_idle()
        job = await self.store.get_job(job_id)
        events = await self.store.list_events(job_id)
        self.assertIsNotNone(job)
        assert job is not None
        self.assertEqual(job.status, JobStatus.COMPLETED)
        self.assertEqual(job.attempts, 2)
        self.assertEqual([item.status for item in events], ["queued", "running", "queued", "running", "completed"])

    async def test_worker_dead_letters_after_max_attempts(self) -> None:
        job_id = await self._create_job(max_attempts=2)
        worker = PipelineWorker(
            queue=self.queue,
            store=self.store,
            broker=self.broker,
            scoring_engine=FailingScoringEngine(failures=5),
        )
        await worker.run_until_idle()
        job = await self.store.get_job(job_id)
        self.assertIsNotNone(job)
        assert job is not None
        self.assertEqual(job.status, JobStatus.FAILED)
        self.assertEqual(job.attempts, 2)
        self.assertEqual(await self.queue.peek_dead(), [job_id])


if __name__ == "__main__":
    unittest.main()
