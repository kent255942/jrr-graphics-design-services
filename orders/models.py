from django.db import models
from django.conf import settings
from django.utils import timezone


class Order(models.Model):
    class ApparelType(models.TextChoices):
        T_SHIRT = "t_shirt", "T-Shirt"
        POLO = "polo", "Polo"
        HOODIE = "hoodie", "Hoodie"
        LONG_SLEEVE = "long_sleeve", "Long Sleeve"
        CAP = "cap", "Cap"
        APRON = "apron", "Apron"
        TOTE_BAG = "tote_bag", "Tote Bag"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        IN_REVIEW = "in_review", "In Review"
        IN_DESIGN = "in_design", "In Design"
        COMPLETED = "completed", "Completed"
        DELIVERED = "delivered", "Delivered"

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders_as_client",
    )
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders_as_staff",
    )
    assigned_artist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders_as_artist",
    )
    title = models.CharField(max_length=200)
    apparel_type = models.CharField(
        max_length=20,
        choices=ApparelType.choices,
        default=ApparelType.T_SHIRT,
    )
    quantity = models.PositiveIntegerField()
    deadline = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    design_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.get_apparel_type_display()} x{self.quantity})"


class OrderFile(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="files"
    )
    file = models.FileField(upload_to="order_files/%Y/%m/")
    description = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.description or 'File'} for {self.order}"


class OrderMessage(models.Model):
    class Channel(models.TextChoices):
        STAFF = "staff", "Staff"
        CLIENT = "client", "Client"

    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="messages"
    )
    channel = models.CharField(
        max_length=10,
        choices=Channel.choices,
        default=Channel.STAFF,
        db_index=True,
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_order_messages",
    )
    body = models.TextField()
    read_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="read_order_messages",
        blank=True,
    )
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"[{self.get_channel_display()}] {self.sender} on {self.order}"


class Design(models.Model):
    class ApparelTemplate(models.TextChoices):
        T_SHIRT_FRONT = "t_shirt_front", "T-Shirt Front"
        T_SHIRT_BACK = "t_shirt_back", "T-Shirt Back"
        POLO_FRONT = "polo_front", "Polo Front"
        POLO_BACK = "polo_back", "Polo Back"
        HOODIE_FRONT = "hoodie_front", "Hoodie Front"
        HOODIE_BACK = "hoodie_back", "Hoodie Back"
        CAP_FRONT = "cap_front", "Cap Front"
        TOTE_FRONT = "tote_front", "Tote Bag Front"
        BLANK = "blank", "Blank Canvas"

    APPAREL_PRINT_SIZE = {
        "t_shirt_front": (2400, 3200),
        "t_shirt_back": (2400, 3200),
        "polo_front": (2400, 3200),
        "polo_back": (2400, 3200),
        "hoodie_front": (2400, 3200),
        "hoodie_back": (2400, 3200),
        "cap_front": (2400, 1200),
        "tote_front": (2400, 2400),
        "blank": (2400, 3200),
    }

    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="designs"
    )
    title = models.CharField(max_length=200, default="Untitled Design")
    apparel_template = models.CharField(
        max_length=20,
        choices=ApparelTemplate.choices,
        default=ApparelTemplate.T_SHIRT_FRONT,
    )
    canvas_json = models.TextField(blank=True, default="")
    thumbnail = models.ImageField(
        upload_to="designs/thumbnails/%Y/%m/", blank=True
    )
    exported_file = models.ImageField(
        upload_to="designs/exports/%Y/%m/", blank=True
    )
    is_final = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"Design: {self.title} ({self.get_apparel_template_display()})"

    def get_print_size(self):
        return self.APPAREL_PRINT_SIZE.get(
            self.apparel_template, (2400, 3200)
        )


class Payment(models.Model):
    class PaymentType(models.TextChoices):
        CASH = "cash", "Cash"
        GCASH = "gcash", "GCash"

    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"

    order = models.OneToOneField(
        Order, on_delete=models.CASCADE, related_name="payment"
    )
    type = models.CharField(
        max_length=10,
        choices=PaymentType.choices,
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=10,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        db_index=True,
    )
    reference_number = models.CharField(max_length=100, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.get_type_display()} - {self.amount} ({self.get_status_display()})"
