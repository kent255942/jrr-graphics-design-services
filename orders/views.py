from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .models import Order, OrderMessage
from .services import get_thread, mark_thread_read, send_message


def _serialize(message, user):
    sender = message.sender
    return {
        "id": message.pk,
        "sender": sender.get_full_name() or sender.username,
        "sender_id": sender.pk,
        "initials": _initials(sender),
        "body": message.body,
        "is_own": sender.pk == user.pk,
        "created_at": message.created_at.astimezone(
            timezone.get_current_timezone()
        ).strftime("%b %d, %I:%M %p"),
    }


def _initials(user):
    name = user.get_full_name().strip()
    if not name:
        return user.username[:2].upper()
    parts = name.split()
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()


@login_required
@require_GET
def messages_thread(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    channel = request.GET.get("channel", OrderMessage.Channel.CLIENT)
    if channel not in OrderMessage.Channel.values:
        channel = OrderMessage.Channel.CLIENT
    try:
        qs = get_thread(request.user, order, channel)
    except PermissionDenied:
        return JsonResponse({"ok": False, "error": "Access denied"}, status=403)
    mark_thread_read(request.user, order, channel)
    return JsonResponse(
        {
            "ok": True,
            "channel": channel,
            "messages": [_serialize(m, request.user) for m in qs],
        }
    )


@login_required
@require_POST
def send_message_view(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    channel = request.POST.get("channel", OrderMessage.Channel.CLIENT)
    if channel not in OrderMessage.Channel.values:
        channel = OrderMessage.Channel.CLIENT
    body = request.POST.get("body", "").strip()
    if not body:
        return JsonResponse({"ok": False, "error": "Message cannot be empty"}, status=400)
    try:
        message = send_message(request.user, order, channel, body)
    except PermissionDenied:
        return JsonResponse({"ok": False, "error": "Access denied"}, status=403)
    return JsonResponse({"ok": True, "message": _serialize(message, request.user)})
