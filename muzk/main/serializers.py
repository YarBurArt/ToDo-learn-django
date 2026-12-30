from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ToDoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)


class ToDoUpdate(BaseModel):
    is_complete: bool


class ToDoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    is_complete: bool
    date_created: datetime
