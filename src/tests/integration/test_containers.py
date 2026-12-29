import pytest
import pytest_asyncio

from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

import redis.asyncio as redis
from redis.asyncio import Redis


@pytest.mark.asyncio
async def test_postgres_container(postgres_container):
    url = make_url(postgres_container.get_connection_url())
    async_url = url.set(drivername="postgresql+asyncpg")

    engine = create_async_engine(async_url)

    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT 1"))
            assert result.scalar_one() == 1
    finally:
        await engine.dispose()


def test_redis_container(redis_container):
    client = redis_container.get_client()

    try:
        assert client.ping() is True
    finally:
        client.close()


@pytest.mark.asyncio
async def test_postgres_migrations(migrated_postgres_url):
    engine = create_async_engine(migrated_postgres_url)

    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                text("SELECT version_num FROM alembic_version")
            )
            assert result.scalar_one()
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_db_session(db_session: AsyncSession):
    result = await db_session.execute(text("SELECT 1"))

    assert result.scalar_one() == 1



@pytest.mark.asyncio
async def test_redis_client(redis_client: Redis):
    await redis_client.set("test_key", "test_value")

    value = await redis_client.get("test_key")

    assert value == "test_value"
