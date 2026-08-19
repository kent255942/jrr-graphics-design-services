from django.urls import path

from . import views

app_name = "graphic_artist"

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
    path("design/<int:order_id>/", views.design_editor, name="design_editor"),
    path("design/<int:order_id>/save/", views.design_save, name="design_save"),
    path("design/<int:order_id>/export/", views.design_export, name="design_export"),
]
