from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import get_read_session, get_session
from src.dependencies.cache import CacheServiceDep
from src.mappers.mappers import WarehouseDataMapper
from src.repositories.warehouses import WarehousesRepository
from src.services.warehouse import WarehouseService


def get_warehouse_mapper() -> type[WarehouseDataMapper]:
    return WarehouseDataMapper


def warehouse_service_dependency(session_dependency):
    def dependency(
        session: Annotated[AsyncSession, Depends(session_dependency)],
        data_mapper: Annotated[type[WarehouseDataMapper], Depends(get_warehouse_mapper)],
        cache_service: CacheServiceDep,
    ) -> WarehouseService:
        repository = WarehousesRepository(session)
        return WarehouseService(repository, data_mapper, cache_service)
    return dependency

get_read_warehouse_service = warehouse_service_dependency(get_read_session)
get_warehouse_service = warehouse_service_dependency(get_session)

WarehouseServiceReadDep = Annotated[
    WarehouseService,
    Depends(get_read_warehouse_service),
]

WarehouseServiceDep = Annotated[
    WarehouseService,
    Depends(get_warehouse_service),
]