from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class BasePaginationParams(BaseModel):
    per_page: int = Field(default=5, ge=1, le=100)
    last_seen_created_at: datetime | None = None
    last_seen_id: UUID | None = None


class ProductPaginationParams(BasePaginationParams):
    pass


class UserPaginationParams(BasePaginationParams):
    pass


class WarehousePaginationParams(BasePaginationParams):
    per_page: int = Field(default=6, ge=1, le=100)
