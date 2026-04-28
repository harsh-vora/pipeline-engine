from __future__ import annotations

import unittest

from core.job_state import (
    JobStatus,
    JobTransitionError,
    create_job,
    transition_job,
)


class JobStateTests(unittest.TestCase):
    def test_create_job_starts_queued(self) -> None:
        job, event = create_job("noop", {})
        self.assertEqual(job.status, JobStatus.QUEUED)
        self.assertEqual(event.sequence, 1)
        self.assertEqual(event.status, "queued")

    def test_valid_transitions(self) -> None:
        job, _ = create_job("noop", {})
        transition_job(job, JobStatus.RUNNING, "job started")
        transition_job(job, JobStatus.COMPLETED, "job completed", result={"ok": True})
        self.assertEqual(job.status, JobStatus.COMPLETED)
        self.assertEqual(job.result, {"ok": True})

    def test_invalid_transition_raises(self) -> None:
        job, _ = create_job("noop", {})
        with self.assertRaises(JobTransitionError):
            transition_job(job, JobStatus.COMPLETED, "skip running")


if __name__ == "__main__":
    unittest.main()
