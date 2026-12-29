from decimal import Decimal
from uuid import uuid4

import pytest
import pytest_asyncio

from src.cache.redis_service import RedisCacheService
from src.mappers.mappers import ProductDataMapper
from src.repositories.products import ProductsRepository
from src.services.product import ProductService
from src.models import Product as ProductModel
from src.models import ProductReview as ProductReviewModel


@pytest.fixture
def product_service(db_session, redis_client):
    repository = ProductsRepository(db_session)
    cache_service = RedisCacheService(redis_client)

    return ProductService(
        repository,
        ProductDataMapper,
        cache_service,
    )


@pytest_asyncio.fixture
async def product(db_session):
    product = ProductModel(
        id=uuid4(),
        name="Test product",
        description="Test description",
        price=Decimal("100.00"),
        quantity=10,
        product_reviews=[
            ProductReviewModel(
                id=uuid4(),
                author_name="Test author",
                text="Test review",
                stars=5,
            )
        ],
    )

    db_session.add(product)
    await db_session.flush()

    return product


@pytest.fixture
def redis_cache_service(redis_client):
    return RedisCacheService(redis_client)
