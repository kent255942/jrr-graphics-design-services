from django.core.exceptions import PermissionDenied

from .models import Order, OrderMessage

STAFF_GROUPS = ["Admin", "Accounting", "Graphic Artist"]


def is_staff_user(user):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=STAFF_GROUPS).exists()


def can_view_staff_chat(user):
    return is_staff_user(user)


def can_view_client_chat(user, order):
    return is_staff_user(user) or user == order.client


def can_view_channel(user, order, channel):
    if channel == OrderMessage.Channel.STAFF:
        return can_view_staff_chat(user)
    return can_view_client_chat(user, order)


def get_thread(user, order, channel):
    if not can_view_channel(user, order, channel):
        raise PermissionDenied
    return order.messages.filter(channel=channel).select_related("sender")


def get_unread_count(user, order, channel):
    if not can_view_channel(user, order, channel):
        return 0
    return (
        order.messages.filter(channel=channel)
        .exclude(sender=user)
        .exclude(read_by=user)
        .count()
    )


def mark_thread_read(user, order, channel):
    if not can_view_channel(user, order, channel):
        return 0
    unseen = list(
        order.messages.filter(channel=channel)
        .exclude(sender=user)
        .exclude(read_by=user)
    )
    for message in unseen:
        message.read_by.add(user)
    return len(unseen)


def send_message(user, order, channel, body):
    if not can_view_channel(user, order, channel):
        raise PermissionDenied
    body = (body or "").strip()
    if not body:
        return None
    message = OrderMessage.objects.create(
        order=order, channel=channel, sender=user, body=body
    )
    message.read_by.add(user)
    return message
