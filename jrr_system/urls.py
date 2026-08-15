from django.contrib import admin
from django.urls import path, include
from django.views.generic.base import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="/client/login/", permanent=False)),
    path("django-admin/", admin.site.urls),
    path("accounting/", include("accounting.urls")),
    path("client/", include("client.urls")),
    path("graphic/", include("graphic_artist.urls")),
    path("orders/", include("orders.urls")),
    path("panel/", include("admin_jrr.urls")),
]
