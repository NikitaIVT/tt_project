from typing import Annotated

from fastapi.params import Depends

from src.cache.redis import redis_manager
from src.cache.redis_service import RedisCacheService


def get_cache_service() -> RedisCacheService:
    return RedisCacheService(redis_manager.redis)


CacheServiceDep = Annotated[RedisCacheService, Depends(get_cache_service)]