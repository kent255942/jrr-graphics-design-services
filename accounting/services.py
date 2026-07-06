from django.db import models, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from orders.models import Order, Payment


def get_all_orders():
    return Order.objects.select_related(
        "client", "handled_by", "assigned_artist", "payment"
    )


def get_accounting_stats():
    total_orders = Order.objects.count()
    paid_count = Payment.objects.filter(status=Payment.PaymentStatus.PAID).count()
    pending_count = Payment.objects.filter(
        status=Payment.PaymentStatus.PENDING
    ).count()
    total_revenue = (
        Payment.objects.filter(status=Payment.PaymentStatus.PAID)
        .aggregate(total=models.Sum("amount"))["total"]
        or 0
    )
    return {
        "total_orders": total_orders,
        "paid": paid_count,
        "pending": pending_count,
        "total_revenue": total_revenue,
    }


def record_payment(order_id, form_data):
    order = get_object_or_404(Order, pk=order_id)
    payment, created = Payment.objects.get_or_create(order=order)
    payment.type = form_data["type"]
    payment.amount = form_data["amount"]
    payment.reference_number = form_data.get("reference_number", "")
    payment.status = Payment.PaymentStatus.PAID
    payment.paid_at = timezone.now()
    payment.save()
    return payment
