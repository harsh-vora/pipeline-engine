from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Any, Protocol

import fcntl

from core.config import Settings


class QueueProtocol(Protocol):
    async def enqueue(self, job_id: str) -> None: ...

    async def dequeue(self) -> str | None: ...

    async def dead_letter(self, job_id: str) -> None: ...

    async def acknowledge(self, job_id: str) -> None: ...

    async def peek_all(self) -> list[str]: ...

    async def peek_dead(self) -> list[str]: ...

    async def clear(self) -> None: ...


class JSONQueue:
    def __init__(self, queue_path: Path) -> None:
        self._queue_path = queue_path
        self._lock = asyncio.Lock()

    def _empty_state(self) -> dict[str, list[str]]:
        return {"items": [], "dead_letters": []}

    def _read_state(self) -> dict[str, list[str]]:
        self._queue_path.parent.mkdir(parents=True, exist_ok=True)
        with self._queue_path.open("a+", encoding="utf-8") as handle:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            handle.seek(0)
            raw = handle.read().strip()
            if not raw:
                state = self._empty_state()
            else:
                try:
                    data = json.loads(raw)
                except json.JSONDecodeError:
                    data = self._empty_state()
                items = data.get("items", []) if isinstance(data, dict) else []
                dead = data.get("dead_letters", []) if isinstance(data, dict) else []
                state = {
                    "items": [str(item) for item in items if isinstance(item, str)],
                    "dead_letters": [str(item) for item in dead if isinstance(item, str)],
                }
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
            return state

    def _write_state(self, state: dict[str, list[str]]) -> None:
        self._queue_path.parent.mkdir(parents=True, exist_ok=True)
        with self._queue_path.open("a+", encoding="utf-8") as handle:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            handle.seek(0)
            handle.truncate()
            json.dump(state, handle, indent=2, sort_keys=True)
            handle.flush()
            os.fsync(handle.fileno())
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)

    async def enqueue(self, job_id: str) -> None:
        async with self._lock:
            state = self._read_state()
            state["items"].append(job_id)
            self._write_state(state)

    async def dequeue(self) -> str | None:
        async with self._lock:
            state = self._read_state()
            if not state["items"]:
                return None
            job_id = state["items"].pop(0)
            self._write_state(state)
            return job_id

    async def dead_letter(self, job_id: str) -> None:
        async with self._lock:
            state = self._read_state()
            state["dead_letters"].append(job_id)
            self._write_state(state)

    async def acknowledge(self, job_id: str) -> None:
        _ = job_id

    async def peek_all(self) -> list[str]:
        async with self._lock:
            return list(self._read_state()["items"])

    async def peek_dead(self) -> list[str]:
        async with self._lock:
            return list(self._read_state()["dead_letters"])

    async def clear(self) -> None:
        async with self._lock:
            self._write_state(self._empty_state())


class RedisQueue:
    def __init__(self, redis_client: Any, *, queue_key: str, dead_queue_key: str) -> None:
        self._redis = redis_client
        self._queue_key = queue_key
        self._dead_queue_key = dead_queue_key

    @classmethod
    def from_url(
        cls,
        redis_url: str,
        *,
        queue_key: str,
        dead_queue_key: str,
    ) -> "RedisQueue":
        import redis.asyncio as aioredis

        client = aioredis.from_url(redis_url, decode_responses=True)
        return cls(client, queue_key=queue_key, dead_queue_key=dead_queue_key)

    async def enqueue(self, job_id: str) -> None:
        await self._redis.rpush(self._queue_key, job_id)

    async def dequeue(self) -> str | None:
        result = await self._redis.lpop(self._queue_key)
        if result is None:
            return None
        return str(result)

    async def dead_letter(self, job_id: str) -> None:
        await self._redis.rpush(self._dead_queue_key, job_id)

    async def acknowledge(self, job_id: str) -> None:
        _ = job_id

    async def peek_all(self) -> list[str]:
        return [str(item) for item in await self._redis.lrange(self._queue_key, 0, -1)]

    async def peek_dead(self) -> list[str]:
        return [
            str(item) for item in await self._redis.lrange(self._dead_queue_key, 0, -1)
        ]

    async def clear(self) -> None:
        await self._redis.delete(self._queue_key)
        await self._redis.delete(self._dead_queue_key)


def build_queue(settings: Settings) -> JSONQueue | RedisQueue:
    if settings.redis_url:
        return RedisQueue.from_url(
            settings.redis_url,
            queue_key=settings.job_queue_key,
            dead_queue_key=settings.dead_queue_key,
        )
    return JSONQueue(settings.queue_path)
