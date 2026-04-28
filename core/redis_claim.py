from __future__ import annotations

from typing import Any


class RedisClaimService:
    def __init__(self, redis_client: Any, *, ttl_seconds: int = 600) -> None:
        self._redis = redis_client
        self._ttl_seconds = ttl_seconds

    @classmethod
    def from_url(cls, redis_url: str, *, ttl_seconds: int = 600) -> "RedisClaimService":
        import redis.asyncio as aioredis

        client = aioredis.from_url(redis_url, decode_responses=True)
        return cls(client, ttl_seconds=ttl_seconds)

    def _key(self, job_id: str) -> str:
        return f"pipeline_engine:job:{job_id}:claim"

    async def try_claim(self, job_id: str, worker_id: str) -> bool:
        return bool(
            await self._redis.set(
                self._key(job_id),
                worker_id,
                nx=True,
                ex=self._ttl_seconds,
            )
        )

    async def is_claimed(self, job_id: str) -> bool:
        return bool(await self._redis.exists(self._key(job_id)))

    async def release(self, job_id: str) -> None:
        await self._redis.delete(self._key(job_id))
