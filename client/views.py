from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LoginForm, RegistrationForm
from .services import get_client_orders, get_client_stats, register_client


def client_required(view_func):
    decorated_view = login_required(view_func, login_url="client:login")

    def _wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return decorated_view(request, *args, **kwargs)
        if not request.user.groups.filter(name="Client").exists() and not request.user.is_superuser:
            messages.error(request, "You do not have client access.")
            return redirect("client:login")
        return view_func(request, *args, **kwargs)

    return _wrapper


def login_view(request):
    if request.user.is_authenticated:
        if request.user.groups.filter(name="Client").exists() or request.user.is_superuser:
            return redirect("client:dashboard")
        logout(request)

    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Welcome, {user.get_full_name() or user.username}!")
        return redirect("client:dashboard")

    return render(request, "client/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("client:login")


def register_view(request):
    if request.user.is_authenticated:
        return redirect("client:dashboard")

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = register_client(form.cleaned_data)
        login(request, user)
        messages.success(request, "Account created successfully!")
        return redirect("client:dashboard")

    return render(request, "client/register.html", {"form": form})


@client_required
def dashboard(request):
    orders = get_client_orders(request.user)
    stats = get_client_stats(request.user)
    return render(request, "client/dashboard.html", {
        "orders": orders,
        "stats": stats,
    })


@client_required
def order_detail(request, order_id):
    order = get_object_or_404(get_client_orders(request.user).prefetch_related("files"), pk=order_id)
    return render(request, "client/order_detail.html", {
        "order": order,
        "chat_order": order,
        "chat_show_staff": False,
        "chat_default_channel": "client",
    })
