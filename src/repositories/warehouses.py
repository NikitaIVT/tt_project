from uuid import UUID

from sqlalchemy import select, or_, and_, inspect
from sqlalchemy.orm import selectinload, with_loader_criteria

from src.models.warehouse import Warehouse as WarehouseModel
from src.models.warehouse_address import WarehouseAddress as WarehouseAddressModel
from src.repositories.base import BaseRepository
from src.repositories.pagination import LimitCreatedAtIDPagination


class WarehousesRepository(BaseRepository):
    model = WarehouseModel
    warehouse_address_model = WarehouseAddressModel

    async def get_all(self, pagination: LimitCreatedAtIDPagination) -> list[WarehouseModel]:
        stmt = (
            select(self.model)
            .where(self.model.is_deleted.is_not(True))
        )

        if (
                pagination.last_seen_created_at is not None
                and pagination.last_seen_id is not None
        ):
            stmt = stmt.where(
                or_(
                    self.model.created_at > pagination.last_seen_created_at,
                    and_(
                        self.model.created_at == pagination.last_seen_created_at,
                        self.model.id > pagination.last_seen_id,
                    ),
                )
            )

        stmt = (
            stmt
            .order_by(self.model.created_at, self.model.id)
            .limit(pagination.limit)
            .options(
                selectinload(
                    self.model.warehouse_address
                )
            )
        )

        res = await self.session.execute(stmt)
        return res.scalars().all()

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
