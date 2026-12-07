from uuid import UUID


from src.mappers.mappers import WarehouseDataMapper
from src.repositories.warehouses import WarehousesRepository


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

    page_schema = WarehousePage
    cursor_schema = WarehouseCursor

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
