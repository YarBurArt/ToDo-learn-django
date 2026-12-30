from collections.abc import Mapping
from http import HTTPStatus
from typing import Any, override

from dmr import Controller, HeaderSpec, NewHeader, ResponseSpec
from dmr.negotiation import ContentType, accepts
from dmr.plugins.msgspec import (
    MsgpackParser,
    MsgpackRenderer,
    MsgspecJsonParser,
    MsgspecJsonRenderer,
    MsgspecSerializer,
)
from dmr.problem_details import ProblemDetailsError, ProblemDetailsModel

PROBLEM_RENDERER = MsgspecJsonRenderer(content_type='application/problem+json')

NO_STORE_HEADERS = {
    'Cache-Control': NewHeader(value='no-store'),
    'Vary': NewHeader(value='Accept'),
}

NO_STORE_HEADER_VALUES = {
    'Cache-Control': 'no-store',
    'Vary': 'Accept',
}

HEADER_SPECS = {
    'Cache-Control': HeaderSpec(),
    'Vary': HeaderSpec(),
}

BAD_REQUEST_RESPONSE = ResponseSpec(
    ProblemDetailsModel,
    status_code=HTTPStatus.BAD_REQUEST,
    description='The request is invalid.',
    headers=HEADER_SPECS,
)


class ApiController(Controller[MsgspecSerializer]):
    """Negotiates msgpack/JSON, Problem JSON errors, and no-store responses."""

    error_model = ProblemDetailsModel
    # JSON first keeps browsers working; msgpack is opt-in via Accept/Content-Type.
    parsers = (MsgspecJsonParser(), MsgpackParser())
    renderers = (MsgspecJsonRenderer(), MsgpackRenderer(), PROBLEM_RENDERER)

    @override
    def format_error(
        self,
        error: str | Exception,
        *,
        loc: str | list[str | int] | None = None,
        error_type: str | None = None,
    ) -> Any:
        if accepts(self.request, ContentType.json_problem_details):
            return ProblemDetailsError.format_error(
                error,
                loc=loc,
                error_type=error_type,
            )
        return super().format_error(error, loc=loc, error_type=error_type)

    @override
    def to_error(
        self,
        raw_data: Any,
        *,
        status_code: HTTPStatus,
        headers: Mapping[str, str] | None = None,
        cookies: Any = None,
        renderer: Any = None,
    ) -> Any:
        if accepts(self.request, ContentType.json_problem_details):
            renderer = PROBLEM_RENDERER
        return super().to_error(
            raw_data,
            status_code=status_code,
            headers={**NO_STORE_HEADER_VALUES, **(headers or {})},
            cookies=cookies,
            renderer=renderer,
        )


def not_found_response(description: str) -> ResponseSpec:
    return ResponseSpec(
        ProblemDetailsModel,
        status_code=HTTPStatus.NOT_FOUND,
        description=description,
        headers=HEADER_SPECS,
    )


def not_found(controller: ApiController, detail: str) -> Any:
    return ProblemDetailsError.conditional_error(
        detail,
        status_code=HTTPStatus.NOT_FOUND,
        controller=controller,
        type='about:blank',
        title='Not Found',
        instance=controller.request.path,
    )


def format_404_error(
    error: str | Exception,
    *,
    loc: str | list[str | int] | None = None,
    error_type: str | None = None,
) -> Any:
    return ProblemDetailsError.format_error(
        error,
        loc=loc,
        error_type=error_type,
        status_code=HTTPStatus.NOT_FOUND,
        title='Not Found',
    )
