from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.timestamp_soft_delete_mixin import TimestampSoftDeleteMixin
from src.models.user_achievement import UserAchievement


class User(Base, TimestampSoftDeleteMixin):
    __tablename__ = "user"

    username: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    age: Mapped[int] = mapped_column(Integer)

    user_achievements: Mapped[list["UserAchievement"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )