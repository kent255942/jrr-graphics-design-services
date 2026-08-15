from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from orders.models import Order

from .forms import LoginForm, OrderAssignForm, OrderCreateForm, OrderStatusForm
from .services import (
    assign_artist,
    create_order,
    get_dashboard_stats,
    update_order_status,
)


def admin_login_required(view_func):
    decorated_view = login_required(view_func, login_url="admin_jrr:login")

    def _wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return decorated_view(request, *args, **kwargs)
        if not request.user.groups.filter(name="Admin").exists() and not request.user.is_superuser:
            messages.error(request, "You do not have admin staff access.")
            return redirect("admin_jrr:login")
        return view_func(request, *args, **kwargs)

    return _wrapper


def login_view(request):
    if request.user.is_authenticated:
        if request.user.groups.filter(name="Admin").exists() or request.user.is_superuser:
            return redirect("admin_jrr:dashboard")
        logout(request)

    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Welcome back, {user.get_full_name() or user.username}!")
        return redirect("admin_jrr:dashboard")

    return render(request, "admin_jrr/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("admin_jrr:login")


@admin_login_required
def dashboard(request):
    stats = get_dashboard_stats()
    recent_orders = Order.objects.select_related(
        "client", "handled_by", "assigned_artist"
    )[:10]
    return render(request, "admin_jrr/dashboard.html", {
        "stats": stats,
        "recent_orders": recent_orders,
    })


@admin_login_required
def order_list(request):
    status_filter = request.GET.get("status", "")
    search_query = request.GET.get("q", "")

    orders = Order.objects.select_related(
        "client", "handled_by", "assigned_artist"
    )

    if status_filter:
        orders = orders.filter(status=status_filter)

    if search_query:
        orders = orders.filter(
            Q(title__icontains=search_query)
            | Q(client__username__icontains=search_query)
            | Q(client__first_name__icontains=search_query)
            | Q(client__last_name__icontains=search_query)
        )

    return render(request, "admin_jrr/order_list.html", {
        "orders": orders,
        "current_status": status_filter,
        "search_query": search_query,
        "status_choices": Order.Status.choices,
    })


@admin_login_required
def order_create(request):
    form = OrderCreateForm(request.POST or None, request.FILES or None)
    files = request.FILES.getlist("files") if request.FILES else []

    if request.method == "POST" and form.is_valid():
        order = create_order(form.cleaned_data, files, request.user)
        messages.success(request, f"Order '{order.title}' created successfully.")
        return redirect("admin_jrr:order_list")

    return render(request, "admin_jrr/order_create.html", {"form": form})


@admin_login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order.objects.select_related(
        "client", "handled_by", "assigned_artist"
    ).prefetch_related("files"), pk=order_id)

    assign_form = OrderAssignForm()
    status_form = OrderStatusForm()

    if request.method == "POST":
        if "assign_artist" in request.POST:
            assign_form = OrderAssignForm(request.POST)
            if assign_form.is_valid():
                artist = assign_form.cleaned_data["artist"]
                assign_artist(order.pk, artist.pk)
                messages.success(
                    request,
                    f"Order assigned to {artist.get_full_name() or artist.username}.",
                )
                return redirect("admin_jrr:order_detail", order_id=order.pk)

        elif "update_status" in request.POST:
            status_form = OrderStatusForm(request.POST)
            if status_form.is_valid():
                update_order_status(order.pk, status_form.cleaned_data["status"])
                messages.success(request, "Order status updated.")
                return redirect("admin_jrr:order_detail", order_id=order.pk)

    return render(request, "admin_jrr/order_detail.html", {
        "order": order,
        "assign_form": assign_form,
        "status_form": status_form,
        "chat_order": order,
        "chat_show_staff": True,
        "chat_default_channel": "staff",
    })

