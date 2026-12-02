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
        ProductCreate,
        ProductPatch,
        Product,
        ProductDelete,
    ]
):
    read_schema = Product
    delete_schema = ProductDelete

    repository: ProductsRepository
    mapper: type[ProductDataMapper]

    async def get_all(
            self,
            pagination: ProductPaginationParams,
    ) -> ProductPage:
        product_limit = pagination.per_page
        pagination = LimitCreatedAtIDPagination(
            limit=product_limit + 1,
            last_seen_created_at=pagination.last_seen_created_at,
            last_seen_id=pagination.last_seen_id,
        )

        product_models = await self.repository.get_all(pagination)

        has_next = len(product_models) > product_limit
        product_models = product_models[:product_limit]

        items = self.mapper.map_to_schemas(product_models)

        next_cursor = None

        if has_next:
            last_product = product_models[-1]

            next_cursor = ProductCursor(
                created_at=last_product.created_at,
                id=last_product.id,
            )

        return ProductPage(items=items, next_cursor=next_cursor)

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

        return self.mapper.map_to_schema(updated_product)

    async def soft_delete(self, product_id: UUID) -> ProductDelete:
        product = await self._get_one_or_raise(product_id)
        deleted_product = await self.repository.delete(product)
        return self.mapper.map_to_schema(deleted_product, ProductDelete)
