from __future__ import annotations

from core.queue import RedisQueue

from .config import build_settings


def build_redis_queue() -> RedisQueue:
    settings = build_settings()
    if not settings.redis_url:
        raise RuntimeError("PIPELINE_ENGINE_REDIS_URL must be configured.")
    return RedisQueue.from_url(
        settings.redis_url,
        queue_key=settings.job_queue_key,
        dead_queue_key=settings.dead_queue_key,
    )
