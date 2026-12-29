from unittest.mock import AsyncMock

import pytest


@pytest.mark.asyncio
async def test_get_product(api_client, product):
    response = await api_client.get(f"/products/{product.id}")

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == str(product.id)
    assert data["name"] == product.name
    assert len(data["product_reviews"]) == 1


@pytest.mark.asyncio
async def test_get_product_not_found(api_client):
    from uuid import uuid4

    response = await api_client.get(f"/products/{uuid4()}")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_products(api_client, product):
    response = await api_client.get("/products")

    assert response.status_code == 200


@pytest.mark.asyncio
async def test_create_product(api_client):
    response = await api_client.post(
        "/products",
        json={
            "name": "New product",
            "description": "Test description",
            "price": "150.00",
            "quantity": 10,
            "product_reviews": [
                {
                    "author_name": "Test author",
                    "text": "Test review",
                    "stars": 5,
                }
            ],
        },
    )

    assert response.status_code == 201
    assert response.json()["name"] == "New product"
    assert len(response.json()["product_reviews"]) == 1


@pytest.mark.asyncio
async def test_update_product(api_client, product, redis_client):
    cache_key = f"product:{product.id}"

    await api_client.get(f"/products/{product.id}")
    assert await redis_client.get(cache_key) is not None

    response = await api_client.patch(
        f"/products/{product.id}",
        json={
            "name": "Updated product",
            "description": product.description,
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated product"
    assert await redis_client.get(cache_key) is None


@pytest.mark.asyncio
async def test_update_product_not_found(api_client):
    from uuid import uuid4

    response = await api_client.patch(
        f"/products/{uuid4()}",
        json={
            "name": "Updated product",
            "description": "Test description",
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_product(api_client, product, redis_client):
    cache_key = f"product:{product.id}"

    await api_client.get(f"/products/{product.id}")
    assert await redis_client.get(cache_key) is not None

    response = await api_client.delete(f"/products/{product.id}")

    assert response.status_code == 200
    assert await redis_client.get(cache_key) is None


@pytest.mark.asyncio
async def test_delete_product_not_found(api_client):
    from uuid import uuid4

    response = await api_client.delete(f"/products/{uuid4()}")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_product_uses_cache(api_client, product, product_service):
    url = f"/products/{product.id}"

    first_response = await api_client.get(url)
    assert first_response.status_code == 200

    from unittest.mock import AsyncMock

    product_service.repository.get_by_id = AsyncMock(
        side_effect=AssertionError("Database should not be queried")
    )

    second_response = await api_client.get(url)

    assert second_response.status_code == 200
    assert second_response.json() == first_response.json()


@pytest.mark.asyncio
async def test_get_product_after_update(api_client, product):
    url = f"/products/{product.id}"

    await api_client.get(url)

    update_response = await api_client.patch(
        url,
        json={
            "name": "Updated product",
            "description": product.description,
        },
    )
    assert update_response.status_code == 200

    get_response = await api_client.get(url)

    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Updated product"


@pytest.mark.asyncio
async def test_get_product_after_delete(api_client, product):
    url = f"/products/{product.id}"

    delete_response = await api_client.delete(url)
    assert delete_response.status_code == 200

    get_response = await api_client.get(url)

    assert get_response.status_code == 200