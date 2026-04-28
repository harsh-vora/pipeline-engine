from __future__ import annotations

import tempfile
import unittest
import os
from pathlib import Path

from fastapi.testclient import TestClient

from services.api.app.main import create_app


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        root = Path(self.tmpdir.name)
        self.previous_state = os.environ.get("PIPELINE_ENGINE_STATE_PATH")
        self.previous_queue = os.environ.get("PIPELINE_ENGINE_QUEUE_PATH")
        os.environ["PIPELINE_ENGINE_STATE_PATH"] = str(root / "state.json")
        os.environ["PIPELINE_ENGINE_QUEUE_PATH"] = str(root / "queue.json")
        self.client = TestClient(create_app())

    def tearDown(self) -> None:
        if self.previous_state is None:
            os.environ.pop("PIPELINE_ENGINE_STATE_PATH", None)
        else:
            os.environ["PIPELINE_ENGINE_STATE_PATH"] = self.previous_state
        if self.previous_queue is None:
            os.environ.pop("PIPELINE_ENGINE_QUEUE_PATH", None)
        else:
            os.environ["PIPELINE_ENGINE_QUEUE_PATH"] = self.previous_queue
        self.tmpdir.cleanup()

    def test_job_lifecycle_and_sse_route(self) -> None:
        create_response = self.client.post(
            "/jobs",
            json={
                "job_type": "score",
                "payload": {"signals": {"a": 1, "b": 2}},
            },
        )
        self.assertEqual(create_response.status_code, 202)
        payload = create_response.json()
        self.assertEqual(payload["status"], "queued")
        job_id = payload["job_id"]

        detail_response = self.client.get(f"/jobs/{job_id}")
        self.assertEqual(detail_response.status_code, 200)
        detail_payload = detail_response.json()
        self.assertEqual(detail_payload["job_id"], job_id)
        self.assertIn(detail_payload["status"], {"queued", "running", "completed"})

        events_response = self.client.get(f"/jobs/{job_id}/events")
        self.assertEqual(events_response.status_code, 200)
        self.assertEqual(events_response.headers["content-type"], "text/event-stream; charset=utf-8")
        self.assertIn("event: job", events_response.text)
        self.assertIn("\"status\": \"queued\"", events_response.text)

    def test_missing_job_returns_not_found(self) -> None:
        response = self.client.get("/jobs/missing")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
