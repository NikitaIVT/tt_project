from uuid import UUID

from sqlalchemy import select, Sequence
from sqlalchemy.orm import selectinload

from src.models.warehouse import Warehouse as WarehouseModel
from src.models.warehouse_address import WarehouseAddress as WarehouseAddressModel
from src.repositories.base import BaseRepository


class WarehousesRepository(BaseRepository):
    model = WarehouseModel
    warehouse_address_model = WarehouseAddressModel

    def _get_all_options(self) -> Sequence:
        return (
            selectinload(self.model.warehouse_address),
        )

    async def get_by_id(self, uuid: UUID) -> WarehouseModel | None:
        stmt = select(self.model).where(self.model.id == uuid)

        stmt = stmt.options(
            selectinload(
                self.model.warehouse_address
            )
        )
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def delete(self, data: WarehouseModel) -> WarehouseModel:
        data.is_deleted = True
        data.warehouse_address.is_deleted = True
        await self.session.flush()
        return data

    async def update(
            self,
            data: WarehouseModel,
            warehouse_address: WarehouseModel | None = None,
    ) -> WarehouseModel | None:
        updated_warehouse = await super().update(data)
        if warehouse_address is not None:
            await super().update(warehouse_address)

        await self.session.refresh(updated_warehouse, ["warehouse_address"])

        return updated_warehouse
