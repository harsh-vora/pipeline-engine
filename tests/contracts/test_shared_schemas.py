from __future__ import annotations

import unittest
from pathlib import Path

from pipeline_engine_schemas.feedback import FeedbackObservationModel
from pipeline_engine_schemas.jobs import JobCreateRequest, JobEventModel, JobStatusModel


class SharedSchemaTests(unittest.TestCase):
    def test_python_schemas_validate(self) -> None:
        request = JobCreateRequest(job_type="score", payload={"signals": {"a": 1}})
        self.assertEqual(request.job_type, "score")

        event = JobEventModel(
            sequence=1,
            job_id="job-1",
            status=JobStatusModel.QUEUED,
            message="job queued",
            timestamp="2026-01-01T00:00:00+00:00",
            attempt=0,
        )
        self.assertEqual(event.status, JobStatusModel.QUEUED)

        observation = FeedbackObservationModel(
            subject_id="subject-1",
            item_id="item-1",
            source="manual",
            metrics={"engagement": 10.0},
            window="24h",
            predicted={"engagement": 12.0},
            timestamp="2026-01-01T00:00:00+00:00",
        )
        self.assertEqual(observation.subject_id, "subject-1")

    def test_typescript_contracts_exist(self) -> None:
        generated = Path("packages/schemas/typescript/src/generated.ts").read_text(encoding="utf-8")
        self.assertIn('export type JobStatus = "queued" | "running" | "completed" | "failed";', generated)
        self.assertIn("export interface FeedbackObservation", generated)


if __name__ == "__main__":
    unittest.main()
