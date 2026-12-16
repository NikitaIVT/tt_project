from uuid import UUID, uuid4

from sqlalchemy import select, Sequence, literal, inspect, update
from sqlalchemy.orm import selectinload
from sqlalchemy.dialects.postgresql import insert

from src.models.warehouse import Warehouse as WarehouseModel
from src.models.warehouse_address import WarehouseAddress as WarehouseAddressModel, WarehouseAddress
from src.repositories.base import BaseRepository


class WarehousesRepository(BaseRepository):
    model = WarehouseModel

    def _get_all_options(self) -> Sequence:
        return (
            selectinload(self.model.warehouse_address),
        )

    async def get_by_id(self, object_id: UUID, lock: bool = False) -> WarehouseModel | None:
        stmt = select(self.model).where(self.model.id == object_id)
        stmt = stmt.options(selectinload(self.model.warehouse_address))

        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def delete(self, data: WarehouseModel) -> WarehouseModel:
        data.is_deleted = True
        data.warehouse_address.is_deleted = True
        await self.session.flush()
        return data

    async def update(self, data: WarehouseModel) -> WarehouseModel:
        address = data.warehouse_address
        state = inspect(address)
        table = state.mapper.local_table

        values = {
            attr.key: getattr(address, attr.key)
            for attr in state.mapper.column_attrs
            if state.attrs[attr.key].history.has_changes()
        }

        if values:
            stmt = (
                update(table)
                .where(table.c.id == address.id)
                .values(**values)
            )
            await self.session.execute(stmt)

        return data

    async def create(self, data: WarehouseModel) -> WarehouseModel | None:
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
            return None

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
