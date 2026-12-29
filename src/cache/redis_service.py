import redis.asyncio as redis


class RedisCacheService:

    def __init__(
        self,
        client: redis.Redis,
        ttl: int = 3600,
    ) -> None:
        self.client = client
        self.ttl = ttl

    async def get(self, key: str) -> str | None:
        return await self.client.get(key)

    async def set(self, key: str, value: str) -> None:
        await self.client.set(key, value, ex=self.ttl)

    async def delete(self, key: str) -> None:
        await self.client.delete(key)
