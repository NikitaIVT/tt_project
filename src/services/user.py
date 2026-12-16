from src.mappers.mappers import UserDataMapper
from src.repositories.users import UsersRepository
from src.schemas.users import (
    User,
    UserCursor,
    UserPage
)
from src.models import User as UserModel
from src.services.base import BaseService


class UserService(
    BaseService[
        UserModel,
        User,
    ]
):
    read_schema = User

    repository: UsersRepository
    mapper: type[UserDataMapper]

    page_schema = UserPage
    cursor_schema = UserCursor
