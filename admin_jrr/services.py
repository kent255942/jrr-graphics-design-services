from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from orders.models import Order, OrderFile, Payment


def create_order(form_data, files, handled_by):
    client = form_data["client"]
    order = Order.objects.create(
        client=client,
        handled_by=handled_by,
        title=form_data["title"],
        apparel_type=form_data["apparel_type"],
        quantity=form_data["quantity"],
        deadline=form_data["deadline"],
        design_notes=form_data.get("design_notes", ""),
    )
    for f in files:
        OrderFile.objects.create(order=order, file=f)
    return order


def assign_artist(order_id, artist_id):
    order = get_object_or_404(Order, pk=order_id)
    artist = get_object_or_404(User, pk=artist_id)
    order.assigned_artist = artist
    order.status = Order.Status.IN_DESIGN
    order.save(update_fields=["assigned_artist", "status", "updated_at"])
    return order


def update_order_status(order_id, new_status):
    order = get_object_or_404(Order, pk=order_id)
    order.status = new_status
    order.save(update_fields=["status", "updated_at"])
    return order


def get_dashboard_stats():
    total = Order.objects.count()
    pending = Order.objects.filter(status=Order.Status.PENDING).count()
    in_design = Order.objects.filter(status=Order.Status.IN_DESIGN).count()
    completed = Order.objects.filter(status=Order.Status.COMPLETED).count()
    delivered = Order.objects.filter(status=Order.Status.DELIVERED).count()
    return {
        "total": total,
        "pending": pending,
        "in_design": in_design,
        "completed": completed,
        "delivered": delivered,
    }
