from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LoginForm, PaymentForm
from .services import get_accounting_stats, get_all_orders, record_payment


def accounting_required(view_func):
    decorated_view = login_required(view_func, login_url="accounting:login")

    def _wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return decorated_view(request, *args, **kwargs)
        if not request.user.groups.filter(name="Accounting").exists() and not request.user.is_superuser:
            messages.error(request, "You do not have accounting access.")
            return redirect("accounting:login")
        return view_func(request, *args, **kwargs)

    return _wrapper


def login_view(request):
    if request.user.is_authenticated:
        if request.user.groups.filter(name="Accounting").exists() or request.user.is_superuser:
            return redirect("accounting:dashboard")
        logout(request)

    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Welcome, {user.get_full_name() or user.username}!")
        return redirect("accounting:dashboard")

    return render(request, "accounting/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("accounting:login")


@accounting_required
def dashboard(request):
    orders = get_all_orders()
    stats = get_accounting_stats()
    return render(request, "accounting/dashboard.html", {
        "orders": orders,
        "stats": stats,
    })


@accounting_required
def order_detail(request, order_id):
    order = get_object_or_404(get_all_orders(), pk=order_id)
    payment_form = PaymentForm()

    if request.method == "POST":
        payment_form = PaymentForm(request.POST)
        if payment_form.is_valid():
            record_payment(order.pk, payment_form.cleaned_data)
            messages.success(request, "Payment recorded successfully.")
            return redirect("accounting:order_detail", order_id=order.pk)

    return render(request, "accounting/order_detail.html", {
        "order": order,
        "payment_form": payment_form,
        "chat_order": order,
        "chat_show_staff": True,
        "chat_default_channel": "client",
    })
