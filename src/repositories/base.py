from uuid import UUID

from sqlalchemy import select, update, Sequence, inspect, or_, and_, text
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Base
from src.repositories.pagination import LimitCreatedAtIDPagination


class BaseRepository[ModelType: Base]:
    model: None

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, uuid: UUID) -> Base | None:
        stmt = select(self.model).where(self.model.id == uuid)
        res = await self.session.execute(stmt)

        return res.scalars().one_or_none()

    async def get_all(self, pagination: LimitCreatedAtIDPagination) -> list[ModelType]:
        stmt = select(self.model).where(self.model.is_deleted.is_not(True))

        if pagination.last_seen_created_at is not None and pagination.last_seen_id is not None:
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
            .options(*self._get_all_options())
        )

        res = await self.session.execute(stmt)
        return res.scalars().all()

    def _get_all_options(self) -> Sequence:
        return ()

    async def create(self, data: Base) -> Base:
        self.session.add(data)
        await self.session.flush()
        return data

    async def update(self, data: Base) -> Base | None:
        state = inspect(data)

        values = {
            attr.key: getattr(data, attr.key)
            for attr in state.mapper.column_attrs
            if state.attrs[attr.key].history.has_changes()
        }
        if values:
            stmt = (
                update(self.model)
                .where(self.model.id == data.id)
                .values(values)
                .returning(self.model)
            )
            await self.session.execute(stmt)
            return data
        return data

    async def delete(self, data: Base) -> Base:
        data.is_deleted = True
        await self.session.flush()
        return data

    async def lock(self, object_id: UUID) -> None:
        await self.session.execute(
            text("""
                SELECT pg_advisory_xact_lock(
                    hashtextextended(:key, 0)
                )
            """),
            {"key": f"warehouse:{object_id}"},
        )
