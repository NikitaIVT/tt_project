from uuid import UUID, uuid4

from sqlalchemy import select, Sequence, func, text, literal, bindparam
from sqlalchemy.orm import selectinload, aliased
from sqlalchemy.dialects.postgresql import insert

from src.exceptions.duplicate_error import DuplicateValueError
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
        address = data.warehouse_address
        warehouse_table = self.model.__table__
        address_table = WarehouseAddress.__table__

        warehouse_values = {
            "id": uuid4(),
            "name": data.name,
            "code": data.code,
            "capacity": data.capacity,
        }

        address_values = {
            "id": uuid4(),
            "city": address.city,
            "street": address.street,
            "building": address.building,
        }

        warehouse_cte = (
            insert(warehouse_table)
            .values(**warehouse_values)
            .on_conflict_do_nothing(
                index_elements=[warehouse_table.c.code]
            )
            .returning(warehouse_table.c.id)
            .cte("inserted_warehouse")
        )

        address_cte = (
            insert(address_table)
            .from_select(
                ["warehouse_id", *address_values.keys()],
                select(
                    warehouse_cte.c.id,
                    *(literal(value) for value in address_values.values()),
                ),
            )
            .returning(address_table.c.warehouse_id)
            .cte("inserted_address")
        )

        stmt = select(address_cte.c.warehouse_id)

        result = await self.session.execute(stmt)
        warehouse_id = result.scalar_one_or_none()

        if warehouse_id is None:
            return None

        stmt = (
            select(self.model)
            .where(self.model.id == warehouse_id)
            .options(selectinload(self.model.warehouse_address))
        )

        result = await self.session.execute(stmt)
        warehouse = result.scalar_one_or_none()

        return warehouse
