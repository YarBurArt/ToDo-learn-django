from datetime import datetime

import msgspec
from muzk.pagination import Page

from .models import ToDo


class ToDoCreate(msgspec.Struct):
    title: str

    def __post_init__(self) -> None:
        self.title = self.title.strip()
        if not self.title or len(self.title) > 500:
            raise msgspec.ValidationError('title must be 1 to 500 characters')


class ToDoUpdate(msgspec.Struct):
    is_complete: bool


class ToDoResponse(msgspec.Struct):
    id: int
    title: str
    is_complete: bool
    date_created: datetime

    @classmethod
    def from_model(cls, todo: ToDo) -> ToDoResponse:
        # msgspec.Struct does not read attributes from Django models.
        return cls(
            id=todo.pk,
            title=todo.title,
            is_complete=todo.is_complete,
            date_created=todo.date_created,
        )


class ToDoPage(Page[ToDoResponse]):
    pass
