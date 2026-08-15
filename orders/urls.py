from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("messages/<int:order_id>/", views.messages_thread, name="messages"),
    path("messages/<int:order_id>/send/", views.send_message_view, name="send_message"),
]
