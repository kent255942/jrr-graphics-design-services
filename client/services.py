from django.contrib.auth.models import Group, User
from django.db import transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404

from orders.models import Order


def get_client_orders(client):
    return Order.objects.filter(client=client).select_related(
        "handled_by", "assigned_artist"
    )


def get_client_stats(client):
    orders = Order.objects.filter(client=client)
    return {
        "total": orders.count(),
        "in_design": orders.filter(status=Order.Status.IN_DESIGN).count(),
        "completed": orders.filter(status=Order.Status.COMPLETED).count(),
        "delivered": orders.filter(status=Order.Status.DELIVERED).count(),
    }


def register_client(form_data):
    with transaction.atomic():
        user = User.objects.create_user(
            username=form_data["username"],
            email=form_data["email"],
            password=form_data["password1"],
            first_name=form_data["first_name"],
            last_name=form_data["last_name"],
        )
        client_group, _ = Group.objects.get_or_create(name="Client")
        user.groups.add(client_group)
    return user
