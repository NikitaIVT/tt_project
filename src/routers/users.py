from uuid import UUID

from cadwyn import VersionedAPIRouter
from starlette import status

from src.dependencies.pagination_params import UserPaginationDep
from src.dependencies.user import UserServiceDep, UserServiceReadDep
from src.schemas.users import UserCreate, User, UserPatch

router = VersionedAPIRouter(prefix="/users", tags=["Пользователи"])


@router.post(
    "",
    response_model=User,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(user_service: UserServiceDep, user: UserCreate):
    return await user_service.create(user)


@router.get(
    "/{user_id}",
    response_model=User
)
async def get_user(user_id: UUID, service: UserServiceReadDep):
    return await service.get_by_id(user_id)


@router.get(
    "",
)
async def get_users(
        pagination: UserPaginationDep,
        service: UserServiceReadDep
):
    return await service.get_all(pagination)


@router.delete("/{user_id}")
async def soft_delete_user(
    user_service: UserServiceDep,
    user_id: UUID,
):
    return await user_service.soft_delete(user_id)


@router.patch("/{user_id}")
async def update_user(
    user_service: UserServiceDep,
    user_id: UUID,
    user: UserPatch,
):
    return await user_service.update(user_id, user)
