from __future__ import annotations

import unittest

from core.redis_claim import RedisClaimService


class FakeRedis:
    def __init__(self) -> None:
        self._store: dict[str, str] = {}

    async def set(self, key: str, value: str, *, nx: bool, ex: int) -> bool:
        _ = ex
        if nx and key in self._store:
            return False
        self._store[key] = value
        return True

    async def exists(self, key: str) -> int:
        return int(key in self._store)

    async def delete(self, key: str) -> None:
        self._store.pop(key, None)


class RedisClaimTests(unittest.IsolatedAsyncioTestCase):
    async def test_try_claim_release_cycle(self) -> None:
        service = RedisClaimService(FakeRedis(), ttl_seconds=30)
        self.assertTrue(await service.try_claim("job-1", "worker-a"))
        self.assertFalse(await service.try_claim("job-1", "worker-b"))
        self.assertTrue(await service.is_claimed("job-1"))
        await service.release("job-1")
        self.assertFalse(await service.is_claimed("job-1"))


if __name__ == "__main__":
    unittest.main()
