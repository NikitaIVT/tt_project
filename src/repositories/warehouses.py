from uuid import UUID

from sqlalchemy import select, Sequence, func, text
from sqlalchemy.orm import selectinload
from sqlalchemy.dialects.postgresql import insert

from src.exceptions.duplicate_error import DuplicateValueError
from src.models.warehouse import Warehouse as WarehouseModel
from src.models.warehouse_address import WarehouseAddress as WarehouseAddressModel
from src.repositories.base import BaseRepository


class WarehousesRepository(BaseRepository):
    model = WarehouseModel

    def _get_all_options(self) -> Sequence:
        return (
            selectinload(self.model.warehouse_address),
        )

    async def get_by_id(self, object_id: UUID, lock: bool = False) -> WarehouseModel | None:
        if lock:
            await self.session.execute(
                text("""
                    SELECT pg_advisory_xact_lock(
                        hashtextextended(:key, 0)
                    )
                """),
                {"key": f"warehouse:{object_id}"},
            )

        stmt = select(self.model).where(self.model.id == object_id)
        stmt = stmt.options(selectinload(self.model.warehouse_address))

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
            warehouse_address: WarehouseAddressModel | None = None,
    ) -> WarehouseModel | None:
        updated_warehouse = await super().update(data)
        await super().update(warehouse_address)
        await self.session.refresh(updated_warehouse, ["warehouse_address"])
        return updated_warehouse

    async def create(self, data: WarehouseModel) -> WarehouseModel:
        values = {
            column.name: getattr(data, column.name)
            for column in self.model.__table__.columns
            if hasattr(data, column.name)
               and getattr(data, column.name) is not None
        }

        stmt = (
            insert(self.model)
            .values(**values)
            .on_conflict_do_nothing(index_elements=[self.model.code])
            .returning(self.model)
        )

        res = await self.session.execute(stmt)
        created = res.scalar_one_or_none()

        if created is None:
            raise DuplicateValueError("code", data.code)

        address = data.warehouse_address

        address_stmt = (
            insert(WarehouseAddressModel)
            .values(
                warehouse_id=created.id,
                city=address.city,
                street=address.street,
                building=address.building,
            )
            .returning(WarehouseAddressModel)
        )

        res = await self.session.execute(address_stmt)
        created_address = res.scalar_one()

        created.warehouse_address = created_address

        return created
