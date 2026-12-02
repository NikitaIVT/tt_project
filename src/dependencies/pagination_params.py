from typing import Annotated

from fastapi import Depends

from src.schemas.pagination_params import ProductPaginationParams, WarehousePaginationParams

ProductPaginationDep = Annotated[ProductPaginationParams, Depends()]
WarehousePaginationDep = Annotated[WarehousePaginationParams, Depends()]
