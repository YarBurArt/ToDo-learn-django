from django.urls import path
from dmr.routing import Router

from . import views

# url react frontend
todo_router = Router(
    'api/',
    [
        path('todo/', views.TodoController.as_view(), name='todo'),
        path(
            'todo/<int:id>/',
            views.TodoDetailController.as_view(),
            name='todo-detail',
        ),
    ],
    tags=['To-dos'],
)

# url sample frontend
urlpatterns = [
    path('', views.index),
    path('index/', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('add_todo/', views.add, name='add'),
    path('update_todo/<int:todo_id>/', views.update, name='update'),
    path('delete_todo/<int:todo_id>/', views.delete, name='delete'),
]
