from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

StrAchievementField = Annotated[str, Field(min_length=1, max_length=100)]
PointsField = Annotated[int, Field(ge=0)]


class AchievementCreate(BaseModel):
    name: StrAchievementField
    description: StrAchievementField
    points: PointsField


class Achievement(AchievementCreate):
    id: UUID

    model_config = ConfigDict(from_attributes=True)


class AchievementDelete(BaseModel):
    id: UUID
    is_deleted: bool

    model_config = ConfigDict(from_attributes=True)