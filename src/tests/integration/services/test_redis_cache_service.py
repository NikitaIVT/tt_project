import pytest


@pytest.mark.asyncio
async def test_set_sets_ttl(redis_cache_service, redis_client):
    key = "test:ttl"

    await redis_cache_service.set(key, "test value")

    ttl = await redis_client.ttl(key)

    assert ttl > 0
    assert ttl <= 3600

from uuid import uuid4

import pytest


@pytest.mark.asyncio
async def test_set_and_get(redis_cache_service):
    key = f"test:{uuid4()}"
    value = "test value"

    await redis_cache_service.set(key, value)

    result = await redis_cache_service.get(key)

    assert result == value


@pytest.mark.asyncio
async def test_get_returns_none_for_missing_key(redis_cache_service):
    key = f"test:{uuid4()}"

    result = await redis_cache_service.get(key)

    assert result is None


@pytest.mark.asyncio
async def test_delete_removes_key(redis_cache_service):
    key = f"test:{uuid4()}"

    await redis_cache_service.set(key, "test value")
    await redis_cache_service.delete(key)

    result = await redis_cache_service.get(key)

    assert result is None