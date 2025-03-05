"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def is_superuser(user):
    """This function checks the user is superuser or not."""
    return user.is_superuser
    # return user.is_authenticated
    # return True


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/admin/", include("core.urls.admin_urls")),  # Admin APIs
    path("api/site/", include("core.urls.site_urls")),  # Site APIs
    # Spectacular schema views
    path(
        "schema/admin/",
        SpectacularAPIView.as_view(urlconf="core.urls.admin_urls"),
        name="admin-schema",
    ),
    path(
        "schema/site/",
        SpectacularAPIView.as_view(urlconf="core.urls.site_urls"),
        name="site-schema",
    ),
    # Swagger UI for each API group
    path(
        "swagger/admin/",
        SpectacularSwaggerView.as_view(url_name="admin-schema"),
        name="admin-swagger",
    ),
    path(
        "swagger/site/",
        SpectacularSwaggerView.as_view(url_name="site-schema"),
        name="site-swagger",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
