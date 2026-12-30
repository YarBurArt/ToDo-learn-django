from http import HTTPStatus
from typing import TypedDict

from django.db.models.query import QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from dmr import APIError, Body, Controller, Path, ResponseSpec, modify
from dmr.errors import ErrorType, format_error
from dmr.plugins.pydantic import PydanticFastSerializer
from pydantic import BaseModel

from .models import ToDo
from .repositories import ToDoRepository
from .serializers import ToDoCreate, ToDoResponse, ToDoUpdate
from .strings import about_me_str, contacts

# TODO: data validation


# data type for validating task display
class TodoView(TypedDict):
    todo_list: QuerySet[ToDo]
    title: str


class TodoId(BaseModel):
    id: int


def _not_found_error(todo_id: int) -> APIError:
    return APIError(
        format_error(
            f'To-do item {todo_id} does not exist.',
            error_type=ErrorType.not_found,
        ),
        status_code=HTTPStatus.NOT_FOUND,
    )


class TodoController(Controller[PydanticFastSerializer]):
    """List and create to-do items."""

    def get(self) -> list[ToDoResponse]:
        """Return all to-do items."""
        return [
            ToDoResponse.model_validate(todo)
            for todo in ToDoRepository().get_all()
        ]

    def post(self, parsed_body: Body[ToDoCreate]) -> ToDoResponse:
        """Create a to-do item."""
        todo = ToDoRepository().create(parsed_body.title)
        return ToDoResponse.model_validate(todo)


class TodoDetailController(Controller[PydanticFastSerializer]):
    """Update and delete a single to-do item."""

    @modify(
        extra_responses=[
            ResponseSpec(
                Controller.error_model,
                status_code=HTTPStatus.NOT_FOUND,
                description='The to-do item does not exist.',
            ),
        ],
    )
    def patch(
        self,
        parsed_body: Body[ToDoUpdate],
        parsed_path: Path[TodoId],
    ) -> ToDoResponse:
        """Set the completion state of a to-do item."""
        todo = ToDoRepository.get_by_id(parsed_path.id)
        if todo is None:
            raise _not_found_error(parsed_path.id)
        todo.is_complete = parsed_body.is_complete
        todo.save(update_fields=['is_complete'])
        return ToDoResponse.model_validate(todo)

    @modify(
        status_code=HTTPStatus.NO_CONTENT,
        extra_responses=[
            ResponseSpec(
                Controller.error_model,
                status_code=HTTPStatus.NOT_FOUND,
                description='The to-do item does not exist.',
            ),
        ],
    )
    def delete(self, parsed_path: Path[TodoId]) -> None:
        """Delete a to-do item."""
        todo = ToDoRepository.get_by_id(parsed_path.id)
        if todo is None:
            raise _not_found_error(parsed_path.id)
        todo.delete()


def index(request: HttpRequest) -> HttpResponse:
    todos = ToDoRepository().get_all()
    context: TodoView = {'todo_list': todos, 'title': 'Главная страница'}
    return render(request, 'main/index.html', context=context)


@require_http_methods(['POST'])
@csrf_exempt
def add(request: HttpRequest) -> HttpResponseRedirect:
    title: str = request.POST['title']
    ToDoRepository().create(title)
    return redirect('index')


def update(request: HttpRequest, todo_id: int = 1) -> HttpResponseRedirect:
    todo = ToDoRepository.get_by_id(todo_id)
    if todo is not None:
        ToDoRepository().update(todo)
    return redirect('index')


def delete(request: HttpRequest, todo_id: int = 1) -> HttpResponseRedirect:
    todo = ToDoRepository.get_by_id(todo_id)
    if todo is not None:
        ToDoRepository().delete(todo)
    return redirect('index')


def about(request: HttpRequest) -> HttpResponse:
    return render(request, 'main/about.html', context={'text': about_me_str})


def contact(request: HttpRequest) -> HttpResponse:
    return render(request, 'main/cont.html', context={'contacts': contacts})
