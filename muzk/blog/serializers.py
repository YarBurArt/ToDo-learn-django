from datetime import datetime

import msgspec
from muzk.pagination import Page

from .models import Post


class PostCreate(msgspec.Struct):
    title: str
    text: str

    def __post_init__(self) -> None:
        self.title = self.title.strip()
        self.text = self.text.strip()
        if not self.title or len(self.title) > 500:
            raise msgspec.ValidationError('title must be 1 to 500 characters')
        if not self.text or len(self.text) > 1500:
            raise msgspec.ValidationError('text must be 1 to 1500 characters')


class PostResponse(msgspec.Struct):
    id: int
    title: str
    text: str
    date_created: datetime

    @classmethod
    def from_model(cls, post: Post) -> PostResponse:
        # msgspec.Struct does not read attributes from Django models.
        return cls(
            id=post.pk,
            title=post.title,
            text=post.text,
            date_created=post.date_created,
        )


class PostPage(Page[PostResponse]):
    pass
