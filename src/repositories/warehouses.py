from uuid import UUID

from sqlalchemy import select, Sequence
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from src.exceptions.duplicate_error import DuplicateValueError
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

    async def update(self, data: WarehouseModel) -> WarehouseModel:
        await self.session.flush()
        return data

    async def create(self, data: WarehouseModel) -> WarehouseModel:
        self.session.add(data)
        try:
            await self.session.flush()
        except IntegrityError:
            raise DuplicateValueError("code", data.code)
        return data
