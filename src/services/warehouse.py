from uuid import UUID

from src.exceptions.entity_not_found import EntityNotFoundError
from src.mappers.mappers import WarehouseDataMapper
from src.repositories.pagination import LimitCreatedAtIDPagination
from src.repositories.warehouses import WarehousesRepository
from src.schemas.pagination_params import WarehousePaginationParams

from src.schemas.warehouses import (
    WarehouseCreate,
    WarehousePatch,
    Warehouse,
    WarehouseDelete,
    WarehouseCursor,
    WarehousePage
)
from src.models import Warehouse as WarehouseModel
from src.services.base import BaseService


class WarehouseService(
    BaseService[
        WarehouseModel,
        WarehouseCreate,
        WarehousePatch,
        Warehouse,
        WarehouseDelete,
    ]
):
    read_schema = Warehouse
    delete_schema = WarehouseDelete

    repository: WarehousesRepository
    mapper: type[WarehouseDataMapper]

    async def get_all(
            self,
            pagination: WarehousePaginationParams,
    ) -> WarehousePage:
        limit = pagination.per_page
        pagination = LimitCreatedAtIDPagination(
            limit=limit + 1,
            last_seen_created_at=pagination.last_seen_created_at,
            last_seen_id=pagination.last_seen_id,
        )

        models = await self.repository.get_all(pagination)

        has_next = len(models) > limit
        models = models[:limit]

        items = self.mapper.map_to_schemas(models)

        next_cursor = None

        if has_next:
            last_product = models[-1]

            next_cursor = WarehouseCursor(
                created_at=last_product.created_at,
                id=last_product.id,
            )

        return WarehousePage(items=items, next_cursor=next_cursor)

    async def update(self, warehouse_id: UUID, warehouse: WarehousePatch) -> Warehouse:
        warehouse_model = await self._get_one_or_raise(warehouse_id)
        self.mapper.map_to_existing_model(warehouse, warehouse_model)

        updated_product = await self.repository.update(
            warehouse_model,
            warehouse_model.warehouse_address,
        )
        return self.mapper.map_to_schema(updated_product)

    async def soft_delete(self, product_id: UUID) -> WarehouseDelete:
        product = await self._get_one_or_raise(product_id)
        deleted_product = await self.repository.delete(product)
        return self.mapper.map_to_schema(deleted_product, WarehouseDelete)
