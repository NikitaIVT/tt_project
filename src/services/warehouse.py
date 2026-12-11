from uuid import UUID

from sqlalchemy.exc import IntegrityError

from src.exceptions.duplicate_error import DuplicateValueError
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
        Warehouse,
    ]
):
    read_schema = Warehouse

    repository: WarehousesRepository
    mapper: type[WarehouseDataMapper]

    page_schema = WarehousePage
    cursor_schema = WarehouseCursor

    async def update(self, warehouse_id: UUID, warehouse: WarehousePatch) -> Warehouse:
        warehouse_model = await self._get_one_or_raise(warehouse_id)
        self.mapper.map_to_existing_model(warehouse, warehouse_model)

        updated_warehouse = await self.repository.update(warehouse_model)
        return self.mapper.map_to_schema(updated_warehouse)

    async def soft_delete(self, warehouse_id: UUID) -> WarehouseDelete:
        warehouse = await self._get_one_or_raise(warehouse_id)
        deleted_warehouse = await self.repository.delete(warehouse)
        return self.mapper.map_to_schema(deleted_warehouse, WarehouseDelete)
