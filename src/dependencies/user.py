from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import get_read_session, get_session
from src.dependencies.cache import CacheServiceDep
from src.mappers.mappers import UserDataMapper
from src.repositories.users import UsersRepository
from src.services.user import UserService


def get_user_mapper() -> type[UserDataMapper]:
    return UserDataMapper


def user_service_dependency(session_dependency):
    def dependency(
        session: Annotated[AsyncSession, Depends(session_dependency)],
        data_mapper: Annotated[type[UserDataMapper], Depends(get_user_mapper)],
        cache_service: CacheServiceDep,
    ) -> UserService:
        repository = UsersRepository(session)
        return UserService(repository, data_mapper, cache_service)

    return dependency


get_read_user_service = user_service_dependency(get_read_session)
get_user_service = user_service_dependency(get_session)


UserServiceReadDep = Annotated[
    UserService,
    Depends(get_read_user_service),
]

UserServiceDep = Annotated[
    UserService,
    Depends(get_user_service),
]