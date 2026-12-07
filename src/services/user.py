from uuid import UUID

from sqlalchemy import select

from src.exceptions.entity_not_found import EntityNotFoundError
from src.mappers.mappers import ProductDataMapper, UserDataMapper
from src.repositories.pagination import LimitCreatedAtIDPagination
from src.repositories.products import ProductsRepository
from src.repositories.users import UsersRepository
from src.schemas.pagination_params import ProductPaginationParams

from src.schemas.users import (
    UserCreate,
    UserPatch,
    User,
    UserDelete,
    UserCursor,
    UserPage
)
from src.models import User as UserModel, Achievement, UserAchievement
from src.services.base import BaseService


class UserService(
    BaseService[
        UserModel,
        UserCreate,
        UserPatch,
        User,
        UserDelete,
    ]
):
    read_schema = User
    delete_schema = UserDelete

    repository: UsersRepository
    mapper: type[UserDataMapper]

    page_schema = UserPage
    cursor_schema = UserCursor

    async def create(self, data: UserCreate) -> User:
        model = self.mapper.map_to_db_model(data)

        achievements = [
            item.achievement
            for item in model.user_achievements
        ]

        existing_achievements = await self.repository.get_existing_achievements(achievements)

        existing_by_key = {
            (item.name, item.description, item.points): item
            for item in existing_achievements
        }

        resolved_achievements = []
        for achievement in achievements:
            key = (achievement.name, achievement.description, achievement.points)
            resolved_achievements.append(existing_by_key.get(key, achievement))

        model.user_achievements = [
            UserAchievement(achievement=achievement)
            for achievement in resolved_achievements
        ]

        created = await self.repository.create(model)

        return self.mapper.map_to_schema(created, self.read_schema)

    def _resolve_achievements(self, achievements: list[Achievement], existing: list[Achievement]) -> list[Achievement]:
        existing_by_key = {
            (item.name, item.description, item.points): item
            for item in existing
        }

        resolved = {}

        for achievement in achievements:
            key = (achievement.name, achievement.description, achievement.points)
            resolved[key] = existing_by_key.get(key, achievement)

        return list(resolved.values())

    async def update(self, user_id: UUID, data: UserPatch) -> User:
        user = await self._get_one_or_raise(user_id)

        update_data = data.model_dump(exclude_unset=True)

        user_achievements = None

        if "achievements" in update_data:
            achievement_ids = list(set(update_data.pop("achievements")))

            achievements = await self.repository.get_achievements_by_ids(achievement_ids)

            found_ids = {achievement.id for achievement in achievements}

            for achievement_id in achievement_ids:
                if achievement_id not in found_ids:
                    raise EntityNotFoundError(achievement_id)

            user_achievements = [
                UserAchievement(achievement_id=achievement_id)
                for achievement_id in achievement_ids
            ]

        update_schema = UserPatch.model_validate(update_data)

        self.mapper.map_to_existing_model(update_schema, user)

        updated_user = await self.repository.update(user, user_achievements)

        return self.mapper.map_to_schema(updated_user, self.read_schema)


