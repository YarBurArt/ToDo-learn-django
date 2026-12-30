from http import HTTPStatus
from typing import TypedDict

import msgspec
from django.db.models.query import QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from dmr import Body, HeaderSpec, Path, Query, ResponseSpec, modify, validate
from muzk.api import (
    BAD_REQUEST_RESPONSE,
    HEADER_SPECS,
    NO_STORE_HEADER_VALUES,
    NO_STORE_HEADERS,
    ApiController,
    not_found_response,
)
from muzk.pagination import ListQuery, paginate

from .models import ToDo
from .repositories import ToDoRepository
from .serializers import ToDoCreate, ToDoPage, ToDoResponse, ToDoUpdate
from .strings import about_me_str, contacts

# TODO: data validation


# data type for validating task display
class TodoView(TypedDict):
    todo_list: QuerySet[ToDo]
    title: str


class TodoId(msgspec.Struct):
    id: int


NOT_FOUND_RESPONSE = not_found_response('The to-do item does not exist.')


class TodoController(ApiController):
    """List and create to-do items."""

    @modify(headers=NO_STORE_HEADERS, extra_responses=[BAD_REQUEST_RESPONSE])
    def get(self, parsed_query: Query[ListQuery]) -> ToDoPage:
        """Return a page of to-do items."""
        return paginate(
            ToDoRepository().get_all(),
            parsed_query,
            self.request,
            ToDoResponse.from_model,
            ToDoPage,
        )

    @modify(headers=NO_STORE_HEADERS)
    def head(self) -> None:
        """Return headers for a page of to-do items."""

    @validate(
        ResponseSpec(
            ToDoResponse,
            status_code=HTTPStatus.CREATED,
            headers={**HEADER_SPECS, 'Location': HeaderSpec()},
        ),
        BAD_REQUEST_RESPONSE,
    )
    def post(self, parsed_body: Body[ToDoCreate]) -> HttpResponse:
        """Create a to-do item."""
        todo = ToDoRepository().create(parsed_body.title)
        return self.to_response(
            ToDoResponse.from_model(todo),
            status_code=HTTPStatus.CREATED,
            headers={
                **NO_STORE_HEADER_VALUES,
                'Location': f'/api/todo/{todo.pk}/',
            },
        )


class TodoDetailController(ApiController):
    """Read, update, and delete a single to-do item."""

    @modify(headers=NO_STORE_HEADERS, extra_responses=[NOT_FOUND_RESPONSE])
    def get(self, parsed_path: Path[TodoId]) -> ToDoResponse:
        """Return a single to-do item."""
        todo = ToDoRepository.get_by_id_or_404(parsed_path.id, self)
        return ToDoResponse.from_model(todo)

    @modify(
        headers=NO_STORE_HEADERS,
        extra_responses=[BAD_REQUEST_RESPONSE, NOT_FOUND_RESPONSE],
    )
    def patch(
        self,
        parsed_body: Body[ToDoUpdate],
        parsed_path: Path[TodoId],
    ) -> ToDoResponse:
        """Set the completion state of a to-do item."""
        todo = ToDoRepository.get_by_id_or_404(parsed_path.id, self)
        todo.is_complete = parsed_body.is_complete
        todo.save(update_fields=['is_complete'])
        return ToDoResponse.from_model(todo)

    @modify(
        headers=NO_STORE_HEADERS,
        status_code=HTTPStatus.NO_CONTENT,
        extra_responses=[NOT_FOUND_RESPONSE],
    )
    def delete(self, parsed_path: Path[TodoId]) -> None:
        """Delete a to-do item."""
        todo = ToDoRepository.get_by_id_or_404(parsed_path.id, self)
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
