from typing import TypedDict

from django.db.models.query import QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from dmr import Body, Controller
from dmr.plugins.pydantic import PydanticFastSerializer

from .models import Post
from .serializers import PostCreate, PostResponse


# data type for validating post display
class PostView(TypedDict):
    post_list: QuerySet[Post]
    title: str


class PostController(Controller[PydanticFastSerializer]):
    """List and create blog posts."""

    def get(self) -> list[PostResponse]:
        """Return all blog posts."""
        return [
            PostResponse.model_validate(post) for post in Post.objects.all()
        ]

    def post(self, parsed_body: Body[PostCreate]) -> PostResponse:
        """Create a blog post."""
        post = Post.objects.create(
            title=parsed_body.title,
            text=parsed_body.text,
            date_created=timezone.now(),
        )
        return PostResponse.model_validate(post)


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
