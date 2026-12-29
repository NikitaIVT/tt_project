import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from src.application import get_app
from src.dependencies.product import (
    get_product_service,
    get_read_product_service,
)


@pytest_asyncio.fixture
async def api_client(product_service):
    app = get_app()

    app.dependency_overrides[get_product_service] = lambda: product_service
    app.dependency_overrides[get_read_product_service] = lambda: product_service

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
        headers={"X-API-VERSION": "2026-11-11"},
    ) as client:
        yield client

    app.dependency_overrides.clear()