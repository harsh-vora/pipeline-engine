from __future__ import annotations

import asyncio
import json
from collections import defaultdict
from contextlib import asynccontextmanager
from typing import AsyncIterator

from core.job_state import JobEvent, is_terminal
from core.persistence import PersistenceStore


class EventBroker:
    def __init__(self) -> None:
        self._subscribers: dict[str, list[asyncio.Queue[JobEvent]]] = defaultdict(list)
        self._lock = asyncio.Lock()

    async def publish(self, event: JobEvent) -> None:
        async with self._lock:
            subscribers = list(self._subscribers.get(event.job_id, []))
        for queue in subscribers:
            await queue.put(event)

    @asynccontextmanager
    async def subscribe(self, job_id: str) -> AsyncIterator[asyncio.Queue[JobEvent]]:
        queue: asyncio.Queue[JobEvent] = asyncio.Queue()
        async with self._lock:
            self._subscribers[job_id].append(queue)
        try:
            yield queue
        finally:
            async with self._lock:
                queues = self._subscribers.get(job_id, [])
                if queue in queues:
                    queues.remove(queue)
                if not queues and job_id in self._subscribers:
                    self._subscribers.pop(job_id, None)


def format_sse(event: JobEvent) -> str:
    payload = json.dumps(event.to_dict(), sort_keys=True)
    return f"event: job\ndata: {payload}\n\n"


async def stream_job_events(
    store: PersistenceStore,
    broker: EventBroker,
    job_id: str,
) -> AsyncIterator[str]:
    history = await store.list_events(job_id)
    seen = {event.sequence for event in history}
    for event in history:
        yield format_sse(event)
    job = await store.get_job(job_id)
    if job is None or is_terminal(job.status):
        return
    async with broker.subscribe(job_id) as queue:
        while True:
            event = await queue.get()
            if event.sequence in seen:
                continue
            seen.add(event.sequence)
            yield format_sse(event)
            if is_terminal(event.status):
                return
