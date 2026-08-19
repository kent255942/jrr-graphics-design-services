from django.contrib import admin

from .models import Design, Order, OrderFile, OrderMessage, Payment


class OrderFileInline(admin.TabularInline):
    model = OrderFile
    extra = 1


class PaymentInline(admin.StackedInline):
    model = Payment
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        "title", "client", "handled_by", "assigned_artist",
        "apparel_type", "quantity", "deadline", "status", "created_at",
    ]
    list_filter = ["status", "apparel_type"]
    search_fields = ["title", "client__username", "design_notes"]
    inlines = [OrderFileInline, PaymentInline]
    date_hierarchy = "created_at"


@admin.register(OrderFile)
class OrderFileAdmin(admin.ModelAdmin):
    list_display = ["order", "description", "uploaded_at"]


@admin.register(OrderMessage)
class OrderMessageAdmin(admin.ModelAdmin):
    list_display = ["order", "channel", "sender", "created_at"]
    list_filter = ["channel", "created_at"]
    search_fields = ["body", "sender__username"]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["order", "type", "amount", "status", "paid_at"]
    list_filter = ["type", "status"]


@admin.register(Design)
class DesignAdmin(admin.ModelAdmin):
    list_display = ["title", "order", "apparel_template", "is_final", "updated_at"]
    list_filter = ["apparel_template", "is_final"]
    search_fields = ["title", "order__title"]
