from blog.urls import post_router
from django.contrib import admin
from django.urls import include, path
from dmr.openapi import build_schema
from dmr.openapi.views import OpenAPIJsonView, RedocView, SwaggerView
from dmr.routing import Router
from main.urls import todo_router

api_router = Router()
api_router.include(todo_router)
api_router.include(post_router)

schema = build_schema(api_router)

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
