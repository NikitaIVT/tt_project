from uuid import UUID

from src.exceptions.entity_not_found import EntityNotFoundError
from src.mappers.mappers import ProductDataMapper
from src.repositories.pagination import LimitCreatedAtIDPagination
from src.repositories.products import ProductsRepository
from src.schemas.pagination_params import ProductPaginationParams

from src.schemas.products import (
    ProductCreate,
    ProductPatch,
    Product,
    ProductDelete, ProductCursor, ProductPage
)
from src.models import Product as ProductModel
from src.services.base import BaseService


class ProductService(
    BaseService[
        ProductModel,
        Product,
        ProductDelete
    ]
):
    read_schema = Product
    delete_schema = ProductDelete

    repository: ProductsRepository
    mapper: type[ProductDataMapper]

    page_schema = ProductPage
    cursor_schema = ProductCursor

    async def _get_one_or_raise(self, object_id: UUID, filters: dict | None = None) -> Product:
        model = await self.repository.get_by_id(object_id, filters)
        if model is None:
            raise EntityNotFoundError(object_id)
        return model

    async def update(self, product_id: UUID, product: ProductPatch) -> Product:
        review_ids = [review.id for review in product.product_reviews or []]

        filters = {
            "id": self.repository.review_model.id.in_(review_ids),
            "is_deleted": self.repository.review_model.is_deleted.is_not(True),
        }

        product_model = await self._get_one_or_raise(product_id, filters)

        if product.product_reviews:
            existing_review_ids = {
                review.id for review in product_model.product_reviews
            }

            for review in product.product_reviews:
                if review.id not in existing_review_ids:
                    raise EntityNotFoundError(review.id)

        self.mapper.map_to_existing_model(product, product_model)

        updated_product = await self.repository.update(
            product_model,
            product_model.product_reviews,
        )

        await self._invalidate_cache(product_id)

        return self.mapper.map_to_schema(updated_product)

    async def soft_delete(self, product_id: UUID) -> ProductDelete:
        product = await self._get_one_or_raise(product_id)
        deleted_product = await self.repository.delete(product)

        await self._invalidate_cache(product_id)

        return self.mapper.map_to_schema(deleted_product, ProductDelete)
