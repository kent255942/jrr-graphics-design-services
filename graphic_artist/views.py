from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.core.files.base import ContentFile
import base64

from orders.models import Design, Order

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
        "designs": order.designs.all(),
    })


@artist_required
def design_editor(request, order_id):
    order = get_object_or_404(
        Order.objects.select_related("client"), pk=order_id
    )
    designs = order.designs.all()
    design_id = request.GET.get("design")
    design = None
    if design_id:
        design = get_object_or_404(Design, pk=design_id, order=order)
    elif designs.exists():
        design = designs.first()

    if not design:
        design = Design.objects.create(
            order=order,
            title=f"{order.title} - Design",
            apparel_template=Design.ApparelTemplate.T_SHIRT_FRONT,
        )

    reference_files = list(
        order.files.values("pk", "file", "description", "uploaded_at")
    )
    for f in reference_files:
        f["url"] = f["file"]

    return render(request, "graphic_artist/design_editor.html", {
        "order": order,
        "design": design,
        "designs": designs,
        "reference_files": reference_files,
        "apparel_choices": Design.ApparelTemplate.choices,
        "print_size": design.get_print_size(),
    })


@artist_required
@require_POST
def design_save(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    design_id = request.POST.get("design_id")
    canvas_json = request.POST.get("canvas_json", "")
    title = request.POST.get("title", "Untitled Design")
    apparel_template = request.POST.get("apparel_template", "t_shirt_front")

    if design_id:
        design = get_object_or_404(Design, pk=design_id, order=order)
        design.canvas_json = canvas_json
        design.title = title
        design.apparel_template = apparel_template
        design.save()
    else:
        design = Design.objects.create(
            order=order,
            title=title,
            apparel_template=apparel_template,
            canvas_json=canvas_json,
        )

    return JsonResponse({"ok": True, "design_id": design.pk})


@artist_required
@require_POST
def design_export(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    design_id = request.POST.get("design_id")
    image_data = request.POST.get("image_data", "")
    title = request.POST.get("title", "Exported Design")
    apparel_template = request.POST.get("apparel_template", "t_shirt_front")

    if not image_data:
        return JsonResponse({"ok": False, "error": "No image data"}, status=400)

    if "," in image_data:
        image_data = image_data.split(",", 1)[1]

    try:
        image_bytes = base64.b64decode(image_data)
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid image data"}, status=400)

    design = None
    if design_id:
        design = get_object_or_404(Design, pk=design_id, order=order)
        design.exported_file.save(
            f"{order.pk}_{design.pk}_export.png",
            ContentFile(image_bytes),
            save=True,
        )
    else:
        design = Design.objects.create(
            order=order,
            title=title,
            apparel_template=apparel_template,
            exported_file=f"designs/exports/{order.pk}_export.png",
        )
        design.exported_file.save(
            f"{order.pk}_export.png",
            ContentFile(image_bytes),
            save=True,
        )

    from orders.models import OrderFile
    OrderFile.objects.create(
        order=order,
        file=design.exported_file,
        description=f"Sublimation Export - {title} ({design.get_apparel_template_display()})",
    )

    return JsonResponse({
        "ok": True,
        "design_id": design.pk,
        "file_url": design.exported_file.url,
    })
