import redis.asyncio as redis

from src.config import settings


class RedisManager:

    def __init__(self):
        self.redis: redis.Redis | None = None

    async def connect(self) -> None:
        self.redis = redis.Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
        )
        await self.redis.ping()

    async def close(self) -> None:
        if self.redis is not None:
            await self.redis.aclose()
            self.redis = None


redis_manager = RedisManager()