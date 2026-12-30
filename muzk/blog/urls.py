from django.urls import path
from dmr.routing import Router

from . import views

post_router = Router(
    'post/api/',
    [
        path('get_posts/', views.PostController.as_view(), name='get-posts'),
    ],
    tags=['Posts'],
)

urlpatterns = [
    path('', views.posts),
    path('create_post/', views.create_post),
    path('add_post/', views.add_new_post, name='add_new_post'),
]
