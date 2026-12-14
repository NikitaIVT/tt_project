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
        warehouse_values, address_values = (
            {
                attr.key: state.dict[attr.key]
                for attr in state.mapper.column_attrs
                if attr.key in state.dict and attr.key != "warehouse_id"
            }
            for state in (
            inspect(data),
            inspect(data.warehouse_address),
        )
        )

        warehouse_values["id"] = warehouse_values.get("id") or uuid4()
        address_values["id"] = address_values.get("id") or uuid4()

        warehouse = (
            insert(self.model)
            .values(**warehouse_values)
            .on_conflict_do_nothing(index_elements=[self.model.code])
            .returning(self.model)
            .cte("warehouse")
        )

        address = (
            insert(WarehouseAddress)
            .from_select(
                ["warehouse_id", *address_values],
                select(
                    warehouse.c.id,
                    *(literal(value) for value in address_values.values()),
                ),
            )
            .returning(WarehouseAddress)
            .cte("address")
        )

        stmt = select(
            *(
                column.label(f"warehouse_{column.name}")
                for column in warehouse.c
            ),
            *(
                column.label(f"address_{column.name}")
                for column in address.c
            ),
        )

        res = await self.session.execute(stmt)
        row = res.mappings().one_or_none()

        if row is None:
            return None

        return self._build_model(row)

    def _build_model(self, row) -> WarehouseModel:
        warehouse_data = {
            column.name: row[f"warehouse_{column.name}"]
            for column in self.model.__table__.columns
        }

        address_data = {
            column.name: row[f"address_{column.name}"]
            for column in WarehouseAddress.__table__.columns
        }

        warehouse = self.model(**warehouse_data)
        warehouse.warehouse_address = WarehouseAddress(**address_data)

        return warehouse