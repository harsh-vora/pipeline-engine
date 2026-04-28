from __future__ import annotations

import asyncio

from core.events import EventBroker
from core.worker import PipelineWorker

from ..observability.logger import log_info
from ..services.persistence import build_persistence_store
from ..services.queue import build_queue
from .config import build_settings


async def run_forever(poll_interval: float = 0.1) -> None:
    settings = build_settings()
    store = build_persistence_store(settings.state_path)
    queue = build_queue(settings)
    broker = EventBroker()
    worker = PipelineWorker(queue=queue, store=store, broker=broker)
    await store.initialize()
    log_info("worker_started", queue_key=settings.job_queue_key)
    while True:
        processed = await worker.run_once()
        if not processed:
            await asyncio.sleep(poll_interval)


def main() -> int:
    asyncio.run(run_forever())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
