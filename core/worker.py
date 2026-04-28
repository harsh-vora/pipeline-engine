from __future__ import annotations

import asyncio
from typing import Any

from core.events import EventBroker
from core.job_state import JobRecord, JobStatus, transition_job
from core.optimization import VersionEvaluator
from core.persistence import PersistenceStore
from core.queue import QueueProtocol
from core.scoring import AverageScoringEngine, ScoringEngine


class PipelineWorker:
    def __init__(
        self,
        *,
        queue: QueueProtocol,
        store: PersistenceStore,
        broker: EventBroker,
        scoring_engine: ScoringEngine | None = None,
        evaluator: VersionEvaluator | None = None,
    ) -> None:
        self.queue = queue
        self.store = store
        self.broker = broker
        self.scoring_engine = scoring_engine or AverageScoringEngine()
        self.evaluator = evaluator or VersionEvaluator()
        self._drain_lock = asyncio.Lock()

    async def run_until_idle(self) -> int:
        async with self._drain_lock:
            processed = 0
            while True:
                did_work = await self.run_once()
                if not did_work:
                    return processed
                processed += 1

    async def run_once(self) -> bool:
        job_id = await self.queue.dequeue()
        if job_id is None:
            return False
        job = await self.store.get_job(job_id)
        if job is None:
            await self.queue.acknowledge(job_id)
            return True

        running_event = transition_job(job, JobStatus.RUNNING, "job started")
        await self.store.record_transition(job, running_event)
        await self.broker.publish(running_event)

        try:
            result = await self._execute(job)
        except Exception as exc:
            job.attempts += 1
            error = str(exc) or exc.__class__.__name__
            if job.attempts < job.max_attempts:
                retry_event = transition_job(
                    job,
                    JobStatus.QUEUED,
                    "job failed; retry queued",
                    error=error,
                )
                await self.store.record_transition(job, retry_event)
                await self.broker.publish(retry_event)
                await self.queue.enqueue(job.job_id)
            else:
                failed_event = transition_job(
                    job,
                    JobStatus.FAILED,
                    "job failed",
                    error=error,
                )
                await self.store.record_transition(job, failed_event)
                await self.broker.publish(failed_event)
                await self.queue.dead_letter(job.job_id)
        else:
            job.attempts += 1
            completed_event = transition_job(
                job,
                JobStatus.COMPLETED,
                "job completed",
                result=result,
            )
            await self.store.record_transition(job, completed_event)
            await self.broker.publish(completed_event)
        finally:
            await self.queue.acknowledge(job_id)
        return True

    async def _execute(self, job: JobRecord) -> dict[str, Any]:
        if job.job_type == "noop":
            return {"ok": True}
        if job.job_type == "score":
            signals = job.payload.get("signals", {})
            if not isinstance(signals, dict):
                raise ValueError("score jobs require a signals object.")
            normalized = {str(key): float(value) for key, value in signals.items()}
            context = job.payload.get("context")
            if context is not None and not isinstance(context, dict):
                raise ValueError("context must be an object when provided.")
            return self.scoring_engine.score(normalized, context)
        if job.job_type == "evaluate":
            candidates = job.payload.get("candidates", [])
            if not isinstance(candidates, list):
                raise ValueError("evaluate jobs require a candidates list.")
            return self.evaluator.evaluate(candidates)
        raise ValueError(f"Unsupported job_type '{job.job_type}'.")
