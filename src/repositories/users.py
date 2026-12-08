from uuid import UUID

from sqlalchemy import select, Sequence, tuple_
from sqlalchemy.orm import selectinload

from src.models.user import User as UserModel
from src.models.achievement import Achievement as AchievementModel
from src.models.user_achievement import UserAchievement as UserAchievementModel


from src.repositories.base import BaseRepository


class UsersRepository(BaseRepository):
    model = UserModel
    achievement_model = AchievementModel
    user_achievements_model = UserAchievementModel

    def _get_all_options(self) -> Sequence:
        return (
            selectinload(
                self.model.user_achievements.and_(
                    self.user_achievements_model.is_deleted.is_not(True),
                )
            ).selectinload(
                self.user_achievements_model.achievement.and_(
                    self.achievement_model.is_deleted.is_not(True),
                )
            ),
        )

    async def get_by_id(self, uuid: UUID) -> UserModel | None:
        stmt = (
            select(self.model)
            .where(
                self.model.id == uuid,
                self.model.is_deleted.is_not(True),
            )
            .options(
                selectinload(
                    self.model.user_achievements.and_(
                        self.user_achievements_model.is_deleted.is_not(True),
                    )
                ).selectinload(
                    self.user_achievements_model.achievement.and_(
                        self.achievement_model.is_deleted.is_not(True),
                    )
                )
            )
        )

        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def get_existing_achievements(self, achievements: list[AchievementModel]) -> list[AchievementModel]:
        if not achievements:
            return []

        achievement_keys = {
            (item.name, item.description, item.points)
            for item in achievements
        }

        stmt = select(self.achievement_model).where(
            tuple_(
                self.achievement_model.name,
                self.achievement_model.description,
                self.achievement_model.points,
            ).in_(achievement_keys),
            self.achievement_model.is_deleted.is_not(True),
        )

        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def delete(self, user: UserModel) -> UserModel:
        user.is_deleted = True
        for user_achievement in user.user_achievements:
            user_achievement.is_deleted = True
        await self.session.flush()
        return user

    async def update(
            self,
            data: UserModel,
            user_achievements: list[UserAchievementModel] | None = None,
    ) -> UserModel | None:
        updated_user = await super().update(data)

        if updated_user is None or user_achievements is None:
            return updated_user

        requested_ids = {
            item.achievement_id or item.achievement.id
            for item in user_achievements
        }

        stmt = select(self.user_achievements_model).where(
            self.user_achievements_model.user_id == updated_user.id,
        )

        res = await self.session.execute(stmt)
        existing_links = res.scalars().all()

        existing_by_achievement_id = {
            item.achievement_id: item
            for item in existing_links
        }

        for link in existing_links:
            if link.achievement_id in requested_ids:
                link.is_deleted = False
            else:
                link.is_deleted = True

        for achievement_id in requested_ids:
            if achievement_id not in existing_by_achievement_id:
                self.session.add(
                    self.user_achievements_model(
                        user_id=updated_user.id,
                        achievement_id=achievement_id,
                    )
                )

        await self.session.flush()

        stmt = (
            select(self.model)
            .where(self.model.id == updated_user.id)
            .options(
                selectinload(
                    self.model.user_achievements.and_(
                        self.user_achievements_model.is_deleted.is_not(True),
                    )
                ).selectinload(
                    self.user_achievements_model.achievement.and_(
                        self.achievement_model.is_deleted.is_not(True),
                    )
                )
            )
            .execution_options(populate_existing=True)
        )

        res = await self.session.execute(stmt)
        return res.scalar_one()

    async def get_achievements_by_ids(self, achievement_ids: list[UUID]) -> list[AchievementModel]:
        if not achievement_ids:
            return []

        stmt = select(self.achievement_model).where(
            self.achievement_model.id.in_(achievement_ids),
            self.achievement_model.is_deleted.is_not(True),
        )

        res = await self.session.execute(stmt)
        return res.scalars().all()
