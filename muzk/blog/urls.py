from django.urls import path
from dmr.routing import Router

from . import views

post_router = Router(
    'api/',
    [
        path('posts/', views.PostController.as_view(), name='posts'),
        path(
            'posts/<int:id>/',
            views.PostDetailController.as_view(),
            name='post-detail',
        ),
    ],
    tags=['Posts'],
)

urlpatterns = [
    path('', views.posts),
    path('create_post/', views.create_post),
    path('add_post/', views.add_new_post, name='add_new_post'),
]
