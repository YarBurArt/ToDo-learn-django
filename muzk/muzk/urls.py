from blog.urls import post_router
from django.contrib import admin
from django.urls import include, path
from dmr.openapi import build_schema
from dmr.openapi.views import OpenAPIJsonView, RedocView, SwaggerView
from dmr.plugins.msgspec import MsgspecSerializer
from dmr.routing import Router, build_404_handler
from main.urls import todo_router

from muzk.api import PROBLEM_RENDERER, format_404_error

api_router = Router()
api_router.include(todo_router)
api_router.include(post_router)

schema = build_schema(api_router)

handler404 = build_404_handler(
    'api/',
    serializer=MsgspecSerializer,
    format_error=format_404_error,
    renderers=[PROBLEM_RENDERER],
)

urlpatterns = [
    path('admin/', admin.site.urls),
    api_router.to_urlpatterns(),
    path(
        'docs/openapi.json',
        OpenAPIJsonView.as_view(schema),
        name='openapi-json',
    ),
    path('docs/swagger/', SwaggerView.as_view(schema), name='swagger'),
    path('docs/redoc/', RedocView.as_view(schema), name='redoc'),
    path('', include('main.urls')),
    path('auth/', include('accounts.urls')),
    path('', include('frontend.urls')),
    path('post/', include('blog.urls')),
]
