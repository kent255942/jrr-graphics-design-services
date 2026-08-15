from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import LoginForm, OrderCompleteForm
from .services import (
    get_artist_stats,
    get_assigned_orders,
    get_order_detail,
    update_order_status,
)


def artist_required(view_func):
    decorated_view = login_required(view_func, login_url="graphic_artist:login")

    def _wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return decorated_view(request, *args, **kwargs)
        if not request.user.groups.filter(name="Graphic Artist").exists() and not request.user.is_superuser:
            messages.error(request, "You do not have graphic artist access.")
            return redirect("graphic_artist:login")
        return view_func(request, *args, **kwargs)

    return _wrapper


def login_view(request):
    if request.user.is_authenticated:
        if request.user.groups.filter(name="Graphic Artist").exists() or request.user.is_superuser:
            return redirect("graphic_artist:dashboard")
        logout(request)

    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Welcome, {user.get_full_name() or user.username}!")
        return redirect("graphic_artist:dashboard")

    return render(request, "graphic_artist/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("graphic_artist:login")


@artist_required
def dashboard(request):
    orders = get_assigned_orders(request.user)
    stats = get_artist_stats(request.user)
    return render(request, "graphic_artist/dashboard.html", {
        "orders": orders,
        "stats": stats,
    })


@artist_required
def order_detail(request, order_id):
    order = get_order_detail(order_id, request.user)
    form = OrderCompleteForm()

    if request.method == "POST":
        form = OrderCompleteForm(request.POST)
        if form.is_valid():
            update_order_status(order.pk, form.cleaned_data["status"], request.user)
            messages.success(request, "Order status updated.")
            return redirect("graphic_artist:order_detail", order_id=order.pk)

    return render(request, "graphic_artist/order_detail.html", {
        "order": order,
        "form": form,
        "chat_order": order,
        "chat_show_staff": True,
        "chat_default_channel": "client",
    })
