from __future__ import annotations

import os
from pathlib import Path

from core.config import Settings


def build_settings() -> Settings:
    root = Path(__file__).resolve().parents[4]
    return Settings(
        state_path=Path(os.getenv("PIPELINE_ENGINE_STATE_PATH", root / "services" / "api" / ".data" / "state.json")),
        queue_path=Path(os.getenv("PIPELINE_ENGINE_QUEUE_PATH", root / "services" / "api" / ".data" / "queue.json")),
        redis_url=os.getenv("PIPELINE_ENGINE_REDIS_URL"),
        job_queue_key=os.getenv("PIPELINE_ENGINE_JOB_QUEUE_KEY", "pipeline_engine:jobs"),
        dead_queue_key=os.getenv("PIPELINE_ENGINE_JOB_DEAD_QUEUE_KEY", "pipeline_engine:jobs:dead"),
        claim_ttl_seconds=int(os.getenv("PIPELINE_ENGINE_CLAIM_TTL_SECONDS", "600")),
        max_attempts=int(os.getenv("PIPELINE_ENGINE_MAX_ATTEMPTS", "3")),
    )
