import pytest
from unittest.mock import AsyncMock

from src.schemas.products import ProductPatch
from src.services.product import ProductService


@pytest.mark.asyncio
async def test_get_by_id_cache_miss(
    product_service: ProductService,
    product,
    redis_client,
):
    result = await product_service.get_by_id(product.id)

    assert result.id == product.id
    assert result.name == product.name
    assert len(result.product_reviews) == 1

    cache_key = f"product:{product.id}"
    cached_data = await redis_client.get(cache_key)

    assert cached_data is not None


@pytest.mark.asyncio
async def test_get_by_id_cache_hit(product_service, product):
    first_result = await product_service.get_by_id(product.id)

    product_service.repository.get_by_id = AsyncMock(
        side_effect=AssertionError("Database should not be queried")
    )

    second_result = await product_service.get_by_id(product.id)
    assert second_result == first_result


@pytest.mark.asyncio
async def test_soft_delete_invalidates_cache(
    product_service,
    product,
    redis_client,
):
    cache_key = f"product:{product.id}"

    await product_service.get_by_id(product.id)
    assert await redis_client.get(cache_key) is not None

    await product_service.soft_delete(product.id)

    assert await redis_client.get(cache_key) is None


@pytest.mark.asyncio
async def test_update_invalidates_cache(
    product_service,
    product,
    redis_client,
):
    cache_key = f"product:{product.id}"

    await product_service.get_by_id(product.id)
    assert await redis_client.get(cache_key) is not None

    patch = ProductPatch(
        name="Updated product",
        description=product.description,
    )
    await product_service.update(product.id, patch)

    assert await redis_client.get(cache_key) is None


@pytest.mark.asyncio
async def test_get_by_id_after_update(
    product_service,
    product,
    redis_client,
):
    cache_key = f"product:{product.id}"

    await product_service.get_by_id(product.id)

    patch = ProductPatch(
        name="Updated product",
        description=product.description,
    )
    await product_service.update(product.id, patch)

    assert await redis_client.get(cache_key) is None

    result = await product_service.get_by_id(product.id)

    assert result.name == "Updated product"

    cached_data = await redis_client.get(cache_key)

    assert cached_data is not None
    assert "Updated product" in cached_data

@pytest.mark.asyncio
async def test_get_by_id_restores_product_from_redis(
    product_service,
    product,
    redis_client,
):
    first_result = await product_service.get_by_id(product.id)

    cache_key = f"product:{product.id}"
    cached_data = await redis_client.get(cache_key)

    assert cached_data is not None

    product_service.repository.get_by_id = AsyncMock(
        side_effect=AssertionError("Database should not be queried")
    )

    second_result = await product_service.get_by_id(product.id)

    assert second_result == first_result
    assert second_result.id == product.id
    assert second_result.name == product.name
    assert len(second_result.product_reviews) == len(product.product_reviews)

    for restored_review, original_review in zip(
        second_result.product_reviews,
        product.product_reviews,
    ):
        assert restored_review.id == original_review.id
        assert restored_review.author_name == original_review.author_name
        assert restored_review.text == original_review.text
        assert restored_review.stars == original_review.stars