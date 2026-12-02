from uuid import UUID

from cadwyn import VersionedAPIRouter
from starlette import status

from src.dependencies.pagination_params import WarehousePaginationDep
from src.dependencies.warehouse import WarehouseServiceDep, WarehouseServiceReadDep
from src.schemas.warehouses import Warehouse, WarehouseCreate, WarehousePatch

router = VersionedAPIRouter(prefix="/warehouses", tags=["Склады"])


@router.get(
    "/{warehouse_id}",
    response_model=Warehouse
)
async def get_warehouse(warehouse_id: UUID, warehouse_service: WarehouseServiceReadDep):
    return await warehouse_service.get_by_id(warehouse_id)


@router.get(
    "",
)
async def get_warehouses(
        warehouse_pagination: WarehousePaginationDep,
        product_service: WarehouseServiceReadDep
):
    return await product_service.get_all(warehouse_pagination)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED
)
async def create_warehouse(
    warehouse_service: WarehouseServiceDep,
    warehouse: WarehouseCreate,
):
    return await warehouse_service.create(warehouse)


@router.patch("/{warehouse_id}")
async def update_warehouse(
    warehouse_service: WarehouseServiceDep,
    warehouse_id: UUID,
    warehouse: WarehousePatch,
):
    return await warehouse_service.update(warehouse_id, warehouse)


@router.delete("/{warehouse_id}")
async def soft_delete_warehouse(
    warehouse_service: WarehouseServiceDep,
    warehouse_id: UUID,
):
    return await warehouse_service.soft_delete(warehouse_id)
