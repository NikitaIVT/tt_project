from datetime import datetime
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.product_review import ProductReview, ProductReviewCreate, ProductReviewPatch, ProductReviewDelete
from src.schemas.warehouses_addresses import WarehouseAddressCreate, WarehouseAddress

StrAddressField = Annotated[str, Field(min_length=1, max_length=100)]

class WarehouseCreate(BaseModel):
    name: StrAddressField
    code: StrAddressField
    capacity: StrAddressField
    warehouse_address: WarehouseAddressCreate


class Warehouse(BaseModel):
    id: UUID
    name: StrAddressField
    code: StrAddressField
    capacity: StrAddressField
    warehouse_address: WarehouseAddress

    model_config = ConfigDict(from_attributes=True)


class WarehousePatch(BaseModel):
    name: StrAddressField | None = None
    code: StrAddressField | None = None
    capacity: StrAddressField | None = None
    warehouse_address: WarehouseAddress  | None = None


class WarehouseDelete(BaseModel):
    id: UUID
    is_deleted: bool = True

    model_config = ConfigDict(from_attributes=True)


class WarehouseCursor(BaseModel):
    created_at: datetime
    id: UUID


class WarehousePage(BaseModel):
    items: list[Warehouse]
    next_cursor: WarehouseCursor | None
