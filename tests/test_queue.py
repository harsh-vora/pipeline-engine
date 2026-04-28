from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from core.queue import JSONQueue


class QueueTests(unittest.IsolatedAsyncioTestCase):
    async def test_json_queue_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            queue = JSONQueue(Path(tmpdir) / "queue.json")
            await queue.enqueue("job-1")
            await queue.enqueue("job-2")
            self.assertEqual(await queue.peek_all(), ["job-1", "job-2"])
            self.assertEqual(await queue.dequeue(), "job-1")
            await queue.dead_letter("job-1")
            self.assertEqual(await queue.peek_all(), ["job-2"])
            self.assertEqual(await queue.peek_dead(), ["job-1"])


if __name__ == "__main__":
    unittest.main()
