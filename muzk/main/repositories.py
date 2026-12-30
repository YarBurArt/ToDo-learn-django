from django.db.models.query import QuerySet
from django.utils import timezone

from .models import ToDo


class ToDoRepository:
    def get_all(self) -> QuerySet[ToDo]:
        return ToDo.objects.all()

    @classmethod
    def get_by_id(cls, todo_id: int) -> ToDo | None:
        return ToDo.objects.filter(pk=todo_id).first()

    def create(self, title: str) -> ToDo:
        todo = ToDo(title=title, date_created=timezone.now())
        todo.save()
        return todo

    def update(self, todo: ToDo) -> ToDo:
        todo.is_complete = not todo.is_complete
        todo.save()
        return todo

    def delete(self, todo: ToDo) -> None:
        todo.delete()
