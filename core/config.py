from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class Settings:
    state_path: Path = Path(".data/state.json")
    queue_path: Path = Path(".data/queue.json")
    redis_url: str | None = None
    job_queue_key: str = "pipeline_engine:jobs"
    dead_queue_key: str = "pipeline_engine:jobs:dead"
    claim_ttl_seconds: int = 600
    max_attempts: int = 3

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            state_path=Path(os.getenv("PIPELINE_ENGINE_STATE_PATH", ".data/state.json")),
            queue_path=Path(os.getenv("PIPELINE_ENGINE_QUEUE_PATH", ".data/queue.json")),
            redis_url=os.getenv("PIPELINE_ENGINE_REDIS_URL"),
            job_queue_key=os.getenv("PIPELINE_ENGINE_JOB_QUEUE_KEY", "pipeline_engine:jobs"),
            dead_queue_key=os.getenv(
                "PIPELINE_ENGINE_JOB_DEAD_QUEUE_KEY",
                "pipeline_engine:jobs:dead",
            ),
            claim_ttl_seconds=int(
                os.getenv("PIPELINE_ENGINE_CLAIM_TTL_SECONDS", "600")
            ),
            max_attempts=int(os.getenv("PIPELINE_ENGINE_MAX_ATTEMPTS", "3")),
        )
