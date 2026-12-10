from sqlalchemy import String, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models import Base
from src.models.timestamp_soft_delete_mixin import TimestampSoftDeleteMixin


class Warehouse(Base, TimestampSoftDeleteMixin):
    __tablename__ = "warehouse"

    name: Mapped[str] = mapped_column(String)
    code: Mapped[str] = mapped_column(String, unique=True)
    capacity: Mapped[int] = mapped_column(Integer)

    version_id: Mapped[int] = mapped_column(Integer, nullable=False)
    __mapper_args__ = {"version_id_col": version_id}

    warehouse_address: Mapped["WarehouseAddress"] = relationship(
        back_populates="warehouse",
        uselist=False,
        cascade="all, delete",
    )
