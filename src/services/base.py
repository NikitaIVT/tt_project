from typing import TypeVar, Generic
from uuid import UUID

from pydantic import BaseModel

from src.cache.redis_service import RedisCacheService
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


class BaseService[ModelType, ReadSchemaType, DeleteSchemaType]:

    read_schema: type[ReadSchemaType]
    delete_schema: type[DeleteSchemaType]

    def __init__(
        self,
        repository: BaseRepository[ModelType],
        mapper: type[DataMapper],
        cache_service: RedisCacheService,
    ):
        self.repository = repository
        self.mapper = mapper
        self.cache_service = cache_service

    async def _get_one_or_raise(self, object_id: UUID) -> ModelType:
        model = await self.repository.get_by_id(object_id)
        if model is None:
            raise EntityNotFoundError(object_id)
        return model

    def _get_cache_key(self, object_id: UUID) -> str:
        table_name = self.repository.model.__tablename__
        return f"{table_name}:{object_id}"

    async def _get_from_cache(self, key: str) -> ReadSchemaType | None:
        cached_data = await self.cache_service.get(key)
        if cached_data is None:
            return None
        return self.mapper.map_from_json(cached_data, self.read_schema)

    async def _set_to_cache(self, key: str, data: ReadSchemaType) -> None:
        await self.cache_service.set(key, data.model_dump_json())

    async def get_by_id(self, object_id: UUID) -> ReadSchemaType:
        cache_key = self._get_cache_key(object_id)

        cached_data = await self._get_from_cache(cache_key)
        print("Каша:", cached_data)
        if cached_data is not None:
            return cached_data

        model = await self._get_one_or_raise(object_id)
        schema = self.mapper.map_to_schema(model, self.read_schema)

        await self._set_to_cache(cache_key, schema)

        return schema

    async def _invalidate_cache(self, object_id: UUID) -> None:
        cache_key = self._get_cache_key(object_id)
        print("Удаляем кеш:")
        await self.cache_service.delete(cache_key)

    async def create(self, data: CreateSchemaType) -> ReadSchemaType:
        model = self.mapper.map_to_db_model(data)
        created = await self.repository.create(model)
        return self.mapper.map_to_schema(created, self.read_schema)

    async def update(self, object_id: UUID, patch_schema: PatchSchemaType) -> ReadSchemaType:
        model = await self._get_one_or_raise(object_id)
        self.mapper.map_to_existing_model(patch_schema, model)
        updated = await self.repository.update(model)
        await self._invalidate_cache(object_id)
        return self.mapper.map_to_schema(updated, self.read_schema)

    async def soft_delete(self, object_id: UUID) -> DeleteSchemaType:
        model = await self._get_one_or_raise(object_id)
        deleted = await self.repository.delete(model)
        await self._invalidate_cache(object_id)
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
