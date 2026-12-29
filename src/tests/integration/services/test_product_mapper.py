import pytest

from src.mappers.mappers import ProductDataMapper


@pytest.mark.asyncio
async def test_product_mapper_round_trip(product):
    schema = ProductDataMapper.map_to_schema(product)

    assert schema.id == product.id
    assert schema.name == product.name
    assert len(schema.product_reviews) == len(product.product_reviews)

    json_data = schema.model_dump_json()

    restored = ProductDataMapper.map_from_json(json_data)

    assert restored == schema
    assert restored.product_reviews == schema.product_reviews