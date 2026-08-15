from django.db.models import Q

from orders.models import Order, Payment


def nav_stats(request):
    """Live counts shown in each portal's sidebar."""

    if not request.user.is_authenticated:
        return {}

    user = request.user
    ctx = {
        "nav_full_name": user.get_full_name() or user.username,
        "nav_initials": "".join(
            part[0] for part in user.get_full_name().split() if part
        )[:2].upper() or user.username[:2].upper(),
    }

    groups = user.groups.values_list("name", flat=True)

    if user.is_superuser or "Admin" in groups:
        base = Order.objects.all()
        ctx.update(
            {
                "nav_pending": base.filter(status=Order.Status.PENDING).count(),
                "nav_in_review": base.filter(status=Order.Status.IN_REVIEW).count(),
                "nav_in_design": base.filter(status=Order.Status.IN_DESIGN).count(),
                "nav_completed": base.filter(status=Order.Status.COMPLETED).count(),
                "nav_delivered": base.filter(status=Order.Status.DELIVERED).count(),
                "nav_total": base.count(),
            }
        )

    if "Graphic Artist" in groups:
        mine = Order.objects.filter(assigned_artist=user)
        ctx.update(
            {
                "nav_my_orders": mine.count(),
                "nav_my_in_design": mine.filter(
                    status=Order.Status.IN_DESIGN
                ).count(),
                "nav_my_completed": mine.filter(
                    status=Order.Status.COMPLETED
                ).count(),
            }
        )

    if "Accounting" in groups:
        payments = Payment.objects.all()
        ctx.update(
            {
                "nav_paid": payments.filter(
                    status=Payment.PaymentStatus.PAID
                ).count(),
                "nav_pending_payments": payments.filter(
                    status=Payment.PaymentStatus.PENDING
                ).count(),
            }
        )

    if "Client" in groups:
        mine = Order.objects.filter(client=user)
        ctx.update(
            {
                "nav_my_orders": mine.count(),
                "nav_my_in_design": mine.filter(
                    status=Order.Status.IN_DESIGN
                ).count(),
                "nav_my_completed": mine.filter(
                    Q(status=Order.Status.COMPLETED)
                    | Q(status=Order.Status.DELIVERED)
                ).count(),
            }
        )

    return ctx
