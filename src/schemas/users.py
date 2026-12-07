from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.achievements import AchievementCreate, Achievement

StrUserField = Annotated[str, Field(min_length=1, max_length=100)]
AgeField = Annotated[int, Field(gt=0)]


class UserCreate(BaseModel):
    name: StrUserField
    username: StrUserField
    age: AgeField

    achievements: list[AchievementCreate] = Field(default_factory=list)


class User(BaseModel):
    id: UUID
    name: StrUserField
    username: StrUserField
    age: AgeField

    achievements: list[Achievement]

    model_config = ConfigDict(from_attributes=True)


class UserPatch(BaseModel):
    name: StrUserField | None = None
    username: StrUserField | None = None
    age: AgeField | None = None

    achievements: list[UUID] = Field(default_factory=list)


class UserDelete(BaseModel):
    id: UUID
    is_deleted: bool

    model_config = ConfigDict(from_attributes=True)


class UserCursor(BaseModel):
    created_at: datetime
    id: UUID


class UserPage(BaseModel):
    items: list[User]
    next_cursor: UserCursor | None
