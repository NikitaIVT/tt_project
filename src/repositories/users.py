from uuid import UUID

from sqlalchemy import select, Sequence
from sqlalchemy.orm import selectinload, with_loader_criteria

from src.models.user import User as UserModel
from src.models.achievement import Achievement as AchievementModel
from src.models.user_achievement import UserAchievement as UserAchievementModel


from src.repositories.base import BaseRepository


class UsersRepository(BaseRepository):
    model = UserModel

    def _get_all_options(self) -> Sequence:
        return (
            selectinload(UserModel.user_achievements)
            .selectinload(UserAchievementModel.achievement),
            with_loader_criteria(
                UserAchievementModel,
                UserAchievementModel.is_deleted.is_not(True),
            ),
            with_loader_criteria(
                AchievementModel,
                AchievementModel.is_deleted.is_not(True),
            ),
        )

    async def get_by_id(self, uuid: UUID) -> UserModel | None:
        stmt = (
            select(self.model)
            .where(
                self.model.id == uuid,
                self.model.is_deleted.is_not(True),
            )
            .options(*self._get_all_options())
        )

        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def delete(self, user: UserModel) -> UserModel:
        user.is_deleted = True
        for user_achievement in user.user_achievements:
            user_achievement.is_deleted = True
        await self.session.flush()
        return user