from __future__ import annotations

import asyncio
from typing import Any

from services.ml.app.pipeline.starter import execute_job
from ..services.ml_client import ServiceMLClient


def build_job_envelope(
    *,
    job_id: str,
    job_type: str,
    payload: dict[str, Any],
    max_attempts: int,
) -> dict[str, Any]:
    return {
        "job_id": job_id,
        "job_type": job_type,
        "payload": payload,
        "attempt": 0,
        "max_attempts": max_attempts,
    }


def should_run_job(status: str) -> bool:
    return status in {"queued", "running"}


async def run_job_async(
    job_type: str,
    payload: dict[str, Any],
    *,
    client: ServiceMLClient | None = None,
) -> dict[str, Any]:
    if client is not None:
        return await client.run_job(job_type, payload)
    return execute_job(job_type, payload)


def run_job(job_type: str, payload: dict[str, Any]) -> dict[str, Any]:
    return asyncio.run(run_job_async(job_type, payload))
