from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Any

import fcntl

from core.job_state import JobEvent, JobRecord


class PersistenceStore:
    def __init__(self, state_path: Path) -> None:
        self._state_path = state_path
        self._lock = asyncio.Lock()

    def _empty_state(self) -> dict[str, Any]:
        return {"jobs": {}, "events": []}

    def _open_locked_state(self) -> Any:
        self._state_path.parent.mkdir(parents=True, exist_ok=True)
        handle = self._state_path.open("a+", encoding="utf-8")
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        return handle

    def _load_state(self, handle: Any) -> dict[str, Any]:
        handle.seek(0)
        raw = handle.read().strip()
        if not raw:
            return self._empty_state()
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return self._empty_state()
        if not isinstance(data, dict):
            return self._empty_state()
        jobs = data.get("jobs", {})
        events = data.get("events", [])
        if not isinstance(jobs, dict):
            jobs = {}
        if not isinstance(events, list):
            events = []
        return {"jobs": jobs, "events": events}

    def _write_state(self, handle: Any, state: dict[str, Any]) -> None:
        handle.seek(0)
        handle.truncate()
        json.dump(state, handle, indent=2, sort_keys=True)
        handle.flush()
        os.fsync(handle.fileno())

    async def initialize(self) -> None:
        async with self._lock:
            handle = self._open_locked_state()
            try:
                state = self._load_state(handle)
                self._write_state(handle, state)
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
                handle.close()

    async def create_job(self, job: JobRecord, event: JobEvent) -> None:
        async with self._lock:
            handle = self._open_locked_state()
            try:
                state = self._load_state(handle)
                state["jobs"][job.job_id] = job.to_dict()
                state["events"].append(event.to_dict())
                self._write_state(handle, state)
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
                handle.close()

    async def save_job(self, job: JobRecord) -> None:
        async with self._lock:
            handle = self._open_locked_state()
            try:
                state = self._load_state(handle)
                state["jobs"][job.job_id] = job.to_dict()
                self._write_state(handle, state)
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
                handle.close()

    async def record_transition(self, job: JobRecord, event: JobEvent) -> None:
        async with self._lock:
            handle = self._open_locked_state()
            try:
                state = self._load_state(handle)
                state["jobs"][job.job_id] = job.to_dict()
                state["events"].append(event.to_dict())
                self._write_state(handle, state)
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
                handle.close()

    async def get_job(self, job_id: str) -> JobRecord | None:
        async with self._lock:
            handle = self._open_locked_state()
            try:
                state = self._load_state(handle)
                data = state["jobs"].get(job_id)
                if data is None:
                    return None
                return JobRecord.from_dict(data)
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
                handle.close()

    async def list_jobs(self) -> list[JobRecord]:
        async with self._lock:
            handle = self._open_locked_state()
            try:
                state = self._load_state(handle)
                return [JobRecord.from_dict(item) for item in state["jobs"].values()]
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
                handle.close()

    async def list_events(self, job_id: str) -> list[JobEvent]:
        async with self._lock:
            handle = self._open_locked_state()
            try:
                state = self._load_state(handle)
                items = [
                    JobEvent.from_dict(item)
                    for item in state["events"]
                    if isinstance(item, dict) and str(item.get("job_id")) == job_id
                ]
                return sorted(items, key=lambda item: item.sequence)
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
                handle.close()
