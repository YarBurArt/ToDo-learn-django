""" cursor pagination for list endpoints """

import base64
from collections.abc import Callable
from http import HTTPStatus
from typing import Any

import msgspec
from django.db.models import QuerySet
from django.http import HttpRequest
from dmr.problem_details import ProblemDetailsError


class ListQuery(msgspec.Struct):
    limit: int = 100
    cursor: str | None = None

    def __post_init__(self) -> None:
        if not 1 <= self.limit <= 500:
            raise msgspec.ValidationError('limit must be between 1 and 500')


# generic page, T is item type, e.g. Page[ToDoResponse]
class Page[T](msgspec.Struct):
    items: list[T]
    next: str | None = None


def encode_cursor(pk: int) -> str:
    """ encode last id as base64 so client treats cursor as opaque token """
    return base64.urlsafe_b64encode(str(pk).encode()).decode().rstrip('=')


def decode_cursor(cursor: str, instance: str) -> int:
    """ decode cursor back to id, invalid cursor -> problem json 400 """
    padded = cursor + '=' * (-len(cursor) % 4)
    try:
        return int(base64.urlsafe_b64decode(padded))
    except (ValueError, UnicodeDecodeError):
        raise ProblemDetailsError(
            'Invalid cursor.',
            status_code=HTTPStatus.BAD_REQUEST,
            type='about:blank',
            title='Bad Request',
            instance=instance,
        ) from None


def paginate[T, P: msgspec.Struct](
    queryset: QuerySet,
    query: ListQuery,
    request: HttpRequest,
    serialize: Callable[[Any], T],
    page_cls: type[P],
) -> P:
    """ take one page of queryset, turn rows into page_cls with next url """
    rows = queryset.order_by('id')
    if query.cursor is not None:
        rows = rows.filter(id__gt=decode_cursor(query.cursor, request.path))
    # fetch limit + 1 to know if next page exists without count query
    items = list(rows[: query.limit + 1])
    has_more = len(items) > query.limit
    items = items[: query.limit]
    next_url = None
    if has_more:
        next_cursor = encode_cursor(items[-1].id)
        next_url = request.build_absolute_uri(
            f'{request.path}?limit={query.limit}&cursor={next_cursor}',
        )
    return page_cls(items=[serialize(item) for item in items], next=next_url)
