from uuid import UUID

from sqlalchemy import String, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models import Base
from src.models.timestamp_soft_delete_mixin import TimestampSoftDeleteMixin


class WarehouseAddress(Base, TimestampSoftDeleteMixin):
    __tablename__ = "warehouse_address"

    warehouse_id: Mapped[UUID] = mapped_column(
        ForeignKey("warehouse.id"),
        unique=True,
    )
    city: Mapped[str] = mapped_column(String)
    street: Mapped[str] = mapped_column(String)
    building: Mapped[str] = mapped_column(String)

    version_id: Mapped[int] = mapped_column(Integer, nullable=False)
    __mapper_args__ = {"version_id_col": version_id}

    warehouse: Mapped["Warehouse"] = relationship(
        back_populates="warehouse_address",
    )
