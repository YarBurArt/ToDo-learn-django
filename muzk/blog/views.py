from http import HTTPStatus
from typing import TypedDict

import msgspec
from django.db.models.query import QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from dmr import Body, HeaderSpec, Path, Query, ResponseSpec, modify, validate
from muzk.api import (
    BAD_REQUEST_RESPONSE,
    HEADER_SPECS,
    NO_STORE_HEADER_VALUES,
    NO_STORE_HEADERS,
    ApiController,
    not_found,
    not_found_response,
)
from muzk.pagination import ListQuery, paginate

from .models import Post
from .serializers import PostCreate, PostPage, PostResponse


# data type for validating post display
class PostView(TypedDict):
    post_list: QuerySet[Post]
    title: str


class PostId(msgspec.Struct):
    id: int


NOT_FOUND_RESPONSE = not_found_response('The blog post does not exist.')


class PostController(ApiController):
    """List and create blog posts."""

    @modify(headers=NO_STORE_HEADERS, extra_responses=[BAD_REQUEST_RESPONSE])
    def get(self, parsed_query: Query[ListQuery]) -> PostPage:
        """Return a page of blog posts."""
        return paginate(
            Post.objects.all(),
            parsed_query,
            self.request,
            PostResponse.from_model,
            PostPage,
        )

    @modify(headers=NO_STORE_HEADERS)
    def head(self) -> None:
        """Return headers for a page of blog posts."""

    @validate(
        ResponseSpec(
            PostResponse,
            status_code=HTTPStatus.CREATED,
            headers={**HEADER_SPECS, 'Location': HeaderSpec()},
        ),
        BAD_REQUEST_RESPONSE,
    )
    def post(self, parsed_body: Body[PostCreate]) -> HttpResponse:
        """Create a blog post."""
        post = Post.objects.create(
            title=parsed_body.title,
            text=parsed_body.text,
            date_created=timezone.now(),
        )
        return self.to_response(
            PostResponse.from_model(post),
            status_code=HTTPStatus.CREATED,
            headers={
                **NO_STORE_HEADER_VALUES,
                'Location': f'/api/posts/{post.pk}/',
            },
        )


class PostDetailController(ApiController):
    """Individual post lookup for links; deleted posts return 404, not an error."""

    @modify(headers=NO_STORE_HEADERS, extra_responses=[NOT_FOUND_RESPONSE])
    def get(self, parsed_path: Path[PostId]) -> PostResponse:
        post = Post.objects.filter(pk=parsed_path.id).first()
        if post is None:
            raise not_found(self, f'Blog post {parsed_path.id} does not exist.')
        return PostResponse.from_model(post)


def posts(request: HttpRequest) -> HttpResponse:
    post_data: QuerySet[Post] = Post.objects.all()
    context: PostView = {'post_list': post_data, 'title': 'Blog'}
    return render(request, 'blog/posts.html', context=context)


def create_post(request: HttpRequest) -> HttpResponse:
    return render(request, 'blog/create_post.html')


@require_http_methods(['POST'])
@csrf_exempt
def add_new_post(request: HttpRequest) -> HttpResponseRedirect:
    title: str = request.POST['title']
    text: str = request.POST['text']
    Post.objects.create(
        title=title,
        text=text,
        date_created=timezone.now(),
    )
    return HttpResponseRedirect('/post')
