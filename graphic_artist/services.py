from django.db.models import Count
from django.shortcuts import get_object_or_404

from orders.models import Order, OrderFile


def get_assigned_orders(artist):
    return Order.objects.filter(assigned_artist=artist).select_related(
        "client", "handled_by"
    )


def get_order_detail(order_id, artist):
    return get_object_or_404(
        Order.objects.select_related("client", "handled_by").prefetch_related("files"),
        pk=order_id,
        assigned_artist=artist,
    )


def update_order_status(order_id, new_status, artist):
    order = get_object_or_404(Order, pk=order_id, assigned_artist=artist)
    order.status = new_status
    order.save(update_fields=["status", "updated_at"])
    return order


def get_artist_stats(artist):
    orders = Order.objects.filter(assigned_artist=artist)
    return {
        "total": orders.count(),
        "in_design": orders.filter(status=Order.Status.IN_DESIGN).count(),
        "completed": orders.filter(status=Order.Status.COMPLETED).count(),
    }
