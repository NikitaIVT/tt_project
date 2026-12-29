from typing import AsyncIterator

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine

from testcontainers.community.postgres import PostgresContainer
from testcontainers.community.redis import RedisContainer

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy.engine import make_url

import redis.asyncio as redis
from redis.asyncio import Redis


@pytest.fixture(scope="session")
def postgres_container():
    with PostgresContainer(
        image="postgres:16",
        username="test",
        password="test",
        dbname="test",
        driver=None,
    ) as container:
        yield container


@pytest.fixture(scope="session")
def redis_container():
    with RedisContainer(image="redis:7") as container:
        yield container


@pytest.fixture(scope="session")
def migrated_postgres_url(postgres_container):
    database_url = make_url(
        postgres_container.get_connection_url()
    ).set(drivername="postgresql+asyncpg")

    project_root = Path(__file__).resolve().parents[2]
    alembic_cfg = Config(project_root / "alembic.ini")

    alembic_cfg.attributes["database_url"] = (
        database_url.render_as_string(hide_password=False)
    )

    command.upgrade(alembic_cfg, "head")

    return database_url


@pytest_asyncio.fixture
async def postgres_engine(
    migrated_postgres_url,
) -> AsyncIterator[AsyncEngine]:
    engine = create_async_engine(
        migrated_postgres_url,
        pool_pre_ping=True,
    )

    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def db_session(
    postgres_engine: AsyncEngine,
) -> AsyncIterator[AsyncSession]:
    async with postgres_engine.connect() as connection:
        transaction = await connection.begin()

        session = AsyncSession(
            bind=connection,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )

        try:
            yield session
        finally:
            await session.close()
            await transaction.rollback()


@pytest_asyncio.fixture
async def redis_client(redis_container) -> AsyncIterator[Redis]:
    host = redis_container.get_container_host_ip()
    port = redis_container.get_exposed_port(6379)

    client = redis.Redis(
        host=host,
        port=int(port),
        decode_responses=True,
    )

    try:
        yield client
    finally:
        await client.aclose()
