from src.mappers.mappers import UserDataMapper
from src.repositories.users import UsersRepository
from src.schemas.users import (
    User,
    UserCursor,
    UserPage, UserDelete
)
from src.models import User as UserModel
from src.services.base import BaseService


class UserService(
    BaseService[
        UserModel,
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
