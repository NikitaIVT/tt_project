from uuid import UUID

from src.exceptions.duplicate_error import DuplicateValueError
from src.exceptions.entity_not_found import EntityNotFoundError
from src.mappers.mappers import WarehouseDataMapper
from src.repositories.warehouses import WarehousesRepository


from src.schemas.warehouses import (
    WarehousePatch,
    Warehouse,
    WarehouseDelete,
    WarehouseCursor,
    WarehousePage, WarehouseCreate
)
from src.models import Warehouse as WarehouseModel
from src.services.base import BaseService


class WarehouseService(
    BaseService[
        WarehouseModel,
        Warehouse,
        WarehousePatch,
    ]
):
    read_schema = Warehouse
    delete_schema = WarehouseDelete

    repository: WarehousesRepository
    mapper: type[WarehouseDataMapper]

    page_schema = WarehousePage
    cursor_schema = WarehouseCursor

    async def update(self, warehouse_id: UUID, warehouse: WarehousePatch) -> Warehouse:
        await self.repository.lock(warehouse_id)
        warehouse_model = await self._get_one_or_raise(warehouse_id, lock=True)
        self.mapper.map_to_existing_model(warehouse, warehouse_model)

        updated_warehouse = await self.repository.update(warehouse_model)

        await self._invalidate_cache(warehouse_id)

        return self.mapper.map_to_schema(updated_warehouse)

    async def soft_delete(self, warehouse_id: UUID) -> WarehouseDelete:
        warehouse = await self._get_one_or_raise(warehouse_id)
        deleted_warehouse = await self.repository.delete(warehouse)

        await self._invalidate_cache(warehouse_id)

        return self.mapper.map_to_schema(deleted_warehouse, WarehouseDelete)

    async def _get_one_or_raise(self, object_id: UUID, lock: bool = False) -> WarehouseModel:
        model = await self.repository.get_by_id(object_id, lock=lock)
        if model is None:
            raise EntityNotFoundError(object_id)
        return model

    async def create(self, data: WarehouseCreate) -> Warehouse:
        model = self.mapper.map_to_db_model(data)
        created = await self.repository.create(model)
        if created is None:
            raise DuplicateValueError("code", data.code)
        return self.mapper.map_to_schema(created, self.read_schema)
