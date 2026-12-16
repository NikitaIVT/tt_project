from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


StrAddressField = Annotated[str, Field(min_length=1, max_length=100)]


class WarehouseAddressCreate(BaseModel):
    city: StrAddressField
    street: StrAddressField
    building: StrAddressField


class WarehouseAddress(WarehouseAddressCreate):
    id: UUID
    warehouse_id: UUID

    model_config = ConfigDict(from_attributes=True)


class WarehouseAddressPatch(BaseModel):
    city: StrAddressField | None = None
    street: StrAddressField | None = None
    building: StrAddressField | None = None


class WarehouseAddressDelete(BaseModel):
    is_deleted: bool = True

    model_config = ConfigDict(from_attributes=True)
