from typing import TypeVar, Generic
from uuid import UUID

from pydantic import BaseModel

from src.exceptions.entity_not_found import EntityNotFoundError
from src.mappers.base import DataMapper
from src.repositories.base import BaseRepository

from src.models import Base
from src.repositories.pagination import LimitCreatedAtIDPagination

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
PatchSchemaType = TypeVar("PatchSchemaType", bound=BaseModel)
ReadSchemaType = TypeVar("ReadSchemaType", bound=BaseModel)
DeleteSchemaType = TypeVar("DeleteSchemaType", bound=BaseModel)


class BaseService[
        ModelType,
        CreateSchemaType,
        PatchSchemaType,
        ReadSchemaType,
        DeleteSchemaType,
    ]:

    read_schema: type[ReadSchemaType]
    delete_schema: type[DeleteSchemaType]
    pagination_params: type[BaseModel]
    page_schema: type[BaseModel]
    cursor_schema: type[BaseModel]

    def __init__(
        self,
        repository: BaseRepository[ModelType],
        mapper: type[DataMapper],
    ):
        self.repository = repository
        self.mapper = mapper

    async def _get_one_or_raise(self, object_id: UUID) -> ModelType:
        model = await self.repository.get_by_id(object_id)
        if model is None:
            raise EntityNotFoundError(object_id)
        return model

    async def get_by_id(self, object_id: UUID) -> ReadSchemaType:
        model = await self._get_one_or_raise(object_id)
        return self.mapper.map_to_schema(model, self.read_schema)

    async def create(self, data: CreateSchemaType) -> ReadSchemaType:
        model = self.mapper.map_to_db_model(data)
        created = await self.repository.create(model)
        return self.mapper.map_to_schema(created, self.read_schema)

    async def update(self, object_id: UUID, patch_schema: PatchSchemaType) -> ReadSchemaType:
        model = await self._get_one_or_raise(object_id)
        self.mapper.map_to_existing_model(patch_schema, model)
        updated = await self.repository.update(model)
        return self.mapper.map_to_schema(updated, self.read_schema)

    async def soft_delete(self, object_id: UUID) -> DeleteSchemaType:
        model = await self._get_one_or_raise(object_id)
        deleted = await self.repository.delete(model)
        return self.mapper.map_to_schema(deleted, self.delete_schema)

    async def get_all(self, pagination: BaseModel) -> BaseModel:
        limit = pagination.per_page

        repository_pagination = LimitCreatedAtIDPagination(
            limit=limit + 1,
            last_seen_created_at=pagination.last_seen_created_at,
            last_seen_id=pagination.last_seen_id,
        )

        models = await self.repository.get_all(repository_pagination)

        has_next = len(models) > limit
        models = models[:limit]

        items = self.mapper.map_to_schemas(models)

        next_cursor = None

        if has_next:
            last_model = models[-1]

            next_cursor = self.cursor_schema(
                created_at=last_model.created_at,
                id=last_model.id,
            )

        return self.page_schema(items=items, next_cursor=next_cursor)
