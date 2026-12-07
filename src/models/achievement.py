from sqlalchemy import String, Integer
from sqlalchemy.orm import mapped_column, Mapped, relationship

from src.models import Base
from src.models.timestamp_soft_delete_mixin import TimestampSoftDeleteMixin


class Achievement(Base, TimestampSoftDeleteMixin):
    __tablename__ = "achievement"

    name: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)
    points: Mapped[int] = mapped_column(Integer)

    user_achievements: Mapped[list["UserAchievement"]] = relationship(back_populates="achievement")