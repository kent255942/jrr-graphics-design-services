from django.urls import path

from . import views

app_name = "client"

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register_view, name="register"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
]
