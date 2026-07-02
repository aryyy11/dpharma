from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path("admin/", admin.site.urls),

    # Auth
    path("api/v1/auth/", include("apps.accounts.urls")),

    # Business modules
    path("api/v1/suppliers/", include("apps.suppliers.urls")),
    path("api/v1/categories/", include("apps.categories.urls")),
    path("api/v1/medicines/", include("apps.medicines.urls")),
    path("api/v1/inventory/", include("apps.inventory.urls")),

    # API Documentation (Swagger / OpenAPI)
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
]
