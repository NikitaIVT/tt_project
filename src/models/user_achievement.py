from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.timestamp_soft_delete_mixin import TimestampSoftDeleteMixin


class UserAchievement(Base, TimestampSoftDeleteMixin):
    __tablename__ = "user_achievement"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("user.id"))
    achievement_id: Mapped[UUID] = mapped_column(ForeignKey("achievement.id"))

    user: Mapped["User"] = relationship(back_populates="user_achievements")
    achievement: Mapped["Achievement"] = relationship(back_populates="user_achievements")
