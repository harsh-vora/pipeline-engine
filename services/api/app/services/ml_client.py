from __future__ import annotations

import os
from typing import Any

import httpx


class ServiceMLClient:
    def __init__(self, base_url: str | None = None) -> None:
        self._base_url = base_url or os.getenv("PIPELINE_ENGINE_ML_BASE_URL", "http://localhost:8001")

    async def run_job(self, job_type: str, payload: dict[str, Any]) -> dict[str, Any]:
        async with httpx.AsyncClient(base_url=self._base_url, timeout=30.0) as client:
            response = await client.post("/execute", json={"job_type": job_type, "payload": payload})
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, dict):
                raise ValueError("Execution service returned a non-object response.")
            return data
