"""Моделі даних сервісу."""

from datetime import datetime
from enum import Enum
from typing import Annotated, TypedDict

from pydantic import BaseModel, ConfigDict, Field, with_config


class ItemStatus(str, Enum):
    new = "new"
    in_progress = "in_progress"
    done = "done"


Description = Annotated[str, Field(max_length=1000)]


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Description = ""
    status: ItemStatus = ItemStatus.new


@with_config(ConfigDict(extra="forbid"))
class ItemUpdate(TypedDict, total=False):
    """Лише передані поля. Значення null не є пропуском поля."""

    title: Annotated[str, Field(min_length=1, max_length=200)]
    description: Description
    status: ItemStatus


class Item(ItemCreate):
    id: int
    created_at: datetime
