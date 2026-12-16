from uuid import UUID

from cadwyn import VersionedAPIRouter
from starlette import status

from src.dependencies.pagination_params import ProductPaginationDep
from src.dependencies.product import ProductServiceDep, ProductServiceReadDep
from src.schemas.products import ProductCreate, ProductPatch, Product

router = VersionedAPIRouter(prefix="/products", tags=["Продукты"])


@router.get(
    "/{product_id}",
    response_model=Product
)
async def get_product(product_id: UUID, product_service: ProductServiceReadDep):
    return await product_service.get_by_id(product_id)


@router.get(
    "",
)
async def get_products(
        product_pagination: ProductPaginationDep,
        product_service: ProductServiceReadDep
):
    return await product_service.get_all(product_pagination)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED
)
async def create_product(
    product_service: ProductServiceDep,
    product: ProductCreate,
):
    return await product_service.create(product)


@router.patch("/{product_id}")
async def update_product(
    product_service: ProductServiceDep,
    product_id: UUID,
    product: ProductPatch,
):
    return await product_service.update(product_id, product)


@router.delete("/{product_id}")
async def soft_delete_product(
    product_service: ProductServiceDep,
    product_id: UUID,
):
    return await product_service.soft_delete(product_id)
