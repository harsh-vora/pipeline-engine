from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from services.api.app.main import create_app
from services.api.app.jobs.config import build_settings


class ServiceApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        root = Path(self.tmpdir.name)
        self.state_path = root / "state.json"
        self.queue_path = root / "queue.json"

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_service_app_job_routes(self) -> None:
        import os

        previous_state = os.environ.get("PIPELINE_ENGINE_STATE_PATH")
        previous_queue = os.environ.get("PIPELINE_ENGINE_QUEUE_PATH")
        os.environ["PIPELINE_ENGINE_STATE_PATH"] = str(self.state_path)
        os.environ["PIPELINE_ENGINE_QUEUE_PATH"] = str(self.queue_path)
        try:
            client = TestClient(create_app())
            create_response = client.post(
                "/jobs",
                json={"job_type": "score", "payload": {"signals": {"a": 1, "b": 2}}},
            )
            self.assertEqual(create_response.status_code, 202)
            job_id = create_response.json()["job_id"]

            detail_response = client.get(f"/jobs/{job_id}")
            self.assertEqual(detail_response.status_code, 200)
            self.assertIn(detail_response.json()["status"], {"queued", "running", "completed"})

            events_response = client.get(f"/jobs/{job_id}/events")
            self.assertEqual(events_response.status_code, 200)
            self.assertIn("event: job", events_response.text)
        finally:
            if previous_state is None:
                os.environ.pop("PIPELINE_ENGINE_STATE_PATH", None)
            else:
                os.environ["PIPELINE_ENGINE_STATE_PATH"] = previous_state
            if previous_queue is None:
                os.environ.pop("PIPELINE_ENGINE_QUEUE_PATH", None)
            else:
                os.environ["PIPELINE_ENGINE_QUEUE_PATH"] = previous_queue


if __name__ == "__main__":
    unittest.main()
