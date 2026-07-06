from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from orders.models import Order, OrderFile, Payment


class Command(BaseCommand):
    help = "Seed 20 realistic demo orders, assignments, files, and payments"

    def handle(self, *args, **options):
        self._ensure_users()
        clients = self._get_group_users("Client")
        staff = self._get_group_users("Admin")
        artists = self._get_group_users("Graphic Artist")
        accountants = self._get_group_users("Accounting")

        self._clear_existing_data()
        self._create_orders(clients, staff, artists)
        self._create_payments(accountants)
        self._create_additional_files()
        self._print_summary()

    def _ensure_users(self):
        if User.objects.count() < 15:
            self.stdout.write(self.style.WARNING(
                "Test accounts not found. Run 'python3 manage.py seed_data' first."
            ))

    def _get_group_users(self, group_name):
        return list(User.objects.filter(groups__name=group_name))

    def _clear_existing_data(self):
        OrderFile.objects.all().delete()
        Payment.objects.all().delete()
        Order.objects.all().delete()
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('orders_order', 'orders_orderfile', 'orders_payment')")
        self.stdout.write("Cleared existing orders, payments, and files.")

    def _create_orders(self, clients, staff, artists):
        today = date.today()

        orders_data = [
            # ── Original 10 orders ──
            {"client": self._u(clients, 0), "handled_by": self._u(staff, 0), "artist": self._u(artists, 0), "title": "Team Building T-Shirts",            "type": Order.ApparelType.T_SHIRT,     "qty": 50, "deadline": today + timedelta(days=14),  "status": Order.Status.IN_DESIGN,   "notes": "JRR company logo on the front left chest. Team name 'CREATIVES 2026' printed at the back. Preferred colors: navy blue and white."},
            {"client": self._u(clients, 1), "handled_by": self._u(staff, 1), "artist": self._u(artists, 1), "title": "Birthday Gift Hoodie",           "type": Order.ApparelType.HOODIE,      "qty": 3,   "deadline": today + timedelta(days=7),   "status": Order.Status.COMPLETED,   "notes": "Custom birthday design with the name 'Miguel' in bold letters. Include a small cake illustration on the sleeve."},
            {"client": self._u(clients, 2), "handled_by": self._u(staff, 0), "artist": self._u(artists, 2), "title": "School Event Polos",             "type": Order.ApparelType.POLO,        "qty": 30,  "deadline": today + timedelta(days=21),  "status": Order.Status.IN_DESIGN,   "notes": "School logo embroidery on the left chest. Color: mint green. Include the school year '2025-2026' below the logo."},
            {"client": self._u(clients, 3), "handled_by": self._u(staff, 1), "artist": None,                   "title": "Family Reunion Shirts",        "type": Order.ApparelType.T_SHIRT,     "qty": 15,  "deadline": today + timedelta(days=30),  "status": Order.Status.PENDING,     "notes": "The Thompson family crest on the front. 'Thompson Reunion 2026' on the back. Color: maroon."},
            {"client": self._u(clients, 4), "handled_by": self._u(staff, 0), "artist": self._u(artists, 3), "title": "Business Tote Bags",            "type": Order.ApparelType.TOTE_BAG,    "qty": 20,  "deadline": today + timedelta(days=12),  "status": Order.Status.IN_DESIGN,   "notes": "One-color screen print. Company name 'Luxe & Co.' in elegant serif font. Color: black ink on natural canvas bags."},
            {"client": self._u(clients, 0), "handled_by": self._u(staff, 1), "artist": self._u(artists, 0), "title": "Concert Cap Order",              "type": Order.ApparelType.CAP,         "qty": 10,  "deadline": today + timedelta(days=5),   "status": Order.Status.DELIVERED,   "notes": "Band logo embroidered on front. 'WORLD TOUR 2026' text on the side. Colors: black caps with white embroidery."},
            {"client": self._u(clients, 1), "handled_by": self._u(staff, 0), "artist": self._u(artists, 1), "title": "Christmas Apron Set",           "type": Order.ApparelType.APRON,       "qty": 8,   "deadline": today + timedelta(days=14),  "status": Order.Status.COMPLETED,   "notes": "Festive Christmas design with snowflakes and reindeer. Each apron personalized with a different family member's name."},
            {"client": self._u(clients, 2), "handled_by": self._u(staff, 1), "artist": None,                   "title": "Company Long Sleeves",        "type": Order.ApparelType.LONG_SLEEVE, "qty": 25,  "deadline": today + timedelta(days=21),  "status": Order.Status.IN_REVIEW,   "notes": "Company logo on front left chest. Full company name down the right sleeve. Color: charcoal gray."},
            {"client": self._u(clients, 3), "handled_by": self._u(staff, 0), "artist": self._u(artists, 2), "title": "Graduation Hoodies",            "type": Order.ApparelType.HOODIE,      "qty": 40,  "deadline": today + timedelta(days=45),  "status": Order.Status.IN_DESIGN,   "notes": "Graduation year '2026' in large font. School name and mascot on back. Colors: royal blue and gold."},
            {"client": self._u(clients, 4), "handled_by": self._u(staff, 0), "artist": None,                   "title": "Vendor Booth Aprons",         "type": Order.ApparelType.APRON,       "qty": 12,  "deadline": today + timedelta(days=10),  "status": Order.Status.PENDING,     "notes": "Business logo prominently on the front pocket area. 'Ask me about our products!' text below. Color: khaki."},
            # ── 10 additional orders ──
            {"client": self._u(clients, 0), "handled_by": self._u(staff, 0), "artist": self._u(artists, 0), "title": "Corporate Jersey Set",          "type": Order.ApparelType.T_SHIRT,     "qty": 60,  "deadline": today - timedelta(days=2),   "status": Order.Status.COMPLETED,   "notes": "Corporate team jersey with department logo front and employee surname at back. Colors: white base with red accents."},
            {"client": self._u(clients, 1), "handled_by": self._u(staff, 1), "artist": self._u(artists, 3), "title": "Restaurant Kitchen Aprons",     "type": Order.ApparelType.APRON,       "qty": 18,  "deadline": today + timedelta(days=18),  "status": Order.Status.IN_REVIEW,   "notes": "Heavy-duty bib aprons with restaurant logo. Include 'KITCHEN STAFF' text below logo. Color: black."},
            {"client": self._u(clients, 2), "handled_by": self._u(staff, 0), "artist": self._u(artists, 1), "title": "Sports Team Jerseys",          "type": Order.ApparelType.T_SHIRT,     "qty": 35,  "deadline": today - timedelta(days=5),   "status": Order.Status.DELIVERED,   "notes": "Full sublimation jerseys. Team name 'TITANS' across chest, player numbers on back. Colors: blue and gold."},
            {"client": self._u(clients, 3), "handled_by": self._u(staff, 1), "artist": self._u(artists, 2), "title": "Promotional Tote Bags",         "type": Order.ApparelType.TOTE_BAG,    "qty": 100, "deadline": today - timedelta(days=10),  "status": Order.Status.COMPLETED,   "notes": "Non-woven promo tote bags with company logo and tagline 'Your Trusted Partner'. Colors: white with green print."},
            {"client": self._u(clients, 4), "handled_by": self._u(staff, 0), "artist": self._u(artists, 3), "title": "Summer Camp Shirts",            "type": Order.ApparelType.T_SHIRT,     "qty": 45,  "deadline": today + timedelta(days=28),  "status": Order.Status.IN_DESIGN,   "notes": "Summer camp activity shirt. Camp name 'Adventure Awaits' with mountain graphic. Colors: bright green."},
            {"client": self._u(clients, 0), "handled_by": self._u(staff, 1), "artist": self._u(artists, 2), "title": "Company Windbreakers",          "type": Order.ApparelType.OTHER,       "qty": 20,  "deadline": today + timedelta(days=35),  "status": Order.Status.IN_DESIGN,   "notes": "Custom windbreaker jackets with company logo on left chest and full back print. Colors: navy blue."},
            {"client": self._u(clients, 1), "handled_by": self._u(staff, 0), "artist": self._u(artists, 0), "title": "Baby Onesie Gift Set",           "type": Order.ApparelType.OTHER,       "qty": 6,   "deadline": today + timedelta(days=4),   "status": Order.Status.PENDING,     "notes": "Set of 6 baby onesies with cute animal designs. Each onesie gets a different animal: elephant, giraffe, lion, monkey, bear, bunny."},
            {"client": self._u(clients, 2), "handled_by": self._u(staff, 1), "artist": self._u(artists, 1), "title": "Company ID Lanyards",            "type": Order.ApparelType.OTHER,       "qty": 80,  "deadline": today + timedelta(days=14),  "status": Order.Status.PENDING,     "notes": "Full-color screen printed lanyards. Company name and logo. Breakaway clasp required. Color: dark blue with white text."},
            {"client": self._u(clients, 3), "handled_by": self._u(staff, 0), "artist": None,                   "title": "Barber Shop Aprons",          "type": Order.ApparelType.APRON,       "qty": 10,  "deadline": today + timedelta(days=20),  "status": Order.Status.PENDING,     "notes": "Vintage-style barber aprons with shop name 'Classic Cuts' embroidered. Include scissor pocket detail. Colors: black and white stripe."},
            {"client": self._u(clients, 4), "handled_by": self._u(staff, 1), "artist": self._u(artists, 0), "title": "School Fundraiser Shirts",       "type": Order.ApparelType.T_SHIRT,     "qty": 150, "deadline": today + timedelta(days=60),  "status": Order.Status.IN_REVIEW,   "notes": "PTA fundraiser event shirts. School mascot on front, sponsor logos on back. Colors: assorted (red, blue, white)."},
        ]

        for i, data in enumerate(orders_data):
            artist = data.pop("artist")
            order = Order.objects.create(
                client=data["client"],
                handled_by=data["handled_by"],
                title=data["title"],
                apparel_type=data["type"],
                quantity=data["qty"],
                deadline=data["deadline"],
                status=data["status"],
                design_notes=data["notes"],
            )
            if artist:
                order.assigned_artist = artist
                order.save()

            today_str = today.strftime("%Y/%m")
            OrderFile.objects.create(
                order=order,
                file=f"order_files/{today_str}/reference_{i+1}.png",
                description=f"Reference image for {order.title}",
            )

        self.stdout.write(self.style.SUCCESS(
            f"Created {len(orders_data)} demo orders."
        ))

    def _create_payments(self, accountants):
        paid_data = [
            ("Team Building T-Shirts",  7500.00, Payment.PaymentType.CASH,   Payment.PaymentStatus.PAID,   timezone.now() - timedelta(days=3)),
            ("Birthday Gift Hoodie",    2700.00, Payment.PaymentType.GCASH,  Payment.PaymentStatus.PAID,   timezone.now() - timedelta(days=6)),
            ("Concert Cap Order",       3000.00, Payment.PaymentType.CASH,   Payment.PaymentStatus.PAID,   timezone.now() - timedelta(days=2)),
            ("Christmas Apron Set",     4000.00, Payment.PaymentType.GCASH,  Payment.PaymentStatus.PAID,   timezone.now() - timedelta(days=10)),
            ("Corporate Jersey Set",    9000.00, Payment.PaymentType.GCASH,  Payment.PaymentStatus.PAID,   timezone.now() - timedelta(days=1)),
            ("Sports Team Jerseys",     5250.00, Payment.PaymentType.CASH,   Payment.PaymentStatus.PAID,   timezone.now() - timedelta(days=4)),
            ("Promotional Tote Bags",   7500.00, Payment.PaymentType.GCASH,  Payment.PaymentStatus.PAID,   timezone.now() - timedelta(days=12)),
        ]

        paid_count = 0
        for title, amount, ptype, pstatus, paid_at in paid_data:
            try:
                order = Order.objects.get(title=title)
            except Order.DoesNotExist:
                continue
            ref = f"GC-{2000 + paid_count}" if ptype == Payment.PaymentType.GCASH else ""
            Payment.objects.create(
                order=order,
                type=ptype,
                amount=amount,
                status=pstatus,
                reference_number=ref,
                paid_at=paid_at,
            )
            paid_count += 1

        paid_order_ids = Payment.objects.values_list("order_id", flat=True)
        pending_orders = Order.objects.exclude(
            id__in=paid_order_ids
        ).filter(status__in=[
            Order.Status.IN_DESIGN, Order.Status.IN_REVIEW, Order.Status.PENDING
        ]).order_by("?")[:3]
        for order in pending_orders:
            Payment.objects.create(
                order=order,
                type=Payment.PaymentType.CASH,
                amount=round(order.quantity * 150 * 0.50, 2),
                status=Payment.PaymentStatus.PENDING,
            )

        paid_order_ids = Payment.objects.values_list("order_id", flat=True)
        dp_orders = Order.objects.exclude(
            id__in=paid_order_ids
        ).filter(status=Order.Status.IN_DESIGN).order_by("?")[:2]
        for order in dp_orders:
            full = order.quantity * 150
            dp = round(full * 0.40, 2)
            Payment.objects.create(
                order=order,
                type=Payment.PaymentType.GCASH,
                amount=dp,
                status=Payment.PaymentStatus.PAID,
                reference_number=f"DP-{3000 + paid_count}",
                paid_at=timezone.now() - timedelta(days=1),
            )
            paid_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Created {paid_count} paid and {len(pending_orders)} pending payments."
        ))

    def _create_additional_files(self):
        extra_files = [
            ("Corporate Jersey Set", "design_mockup_front.png", "Front design mockup"),
            ("Corporate Jersey Set", "design_mockup_back.png", "Back design mockup"),
            ("Sports Team Jerseys", "player_number_sheet.pdf", "Number and name assignment sheet"),
            ("Promotional Tote Bags", "logo_artwork.ai", "Final logo artwork file"),
            ("Graduation Hoodies", "grad_cap_illustration.png", "Graduation cap reference"),
        ]
        for title, filename, desc in extra_files:
            try:
                order = Order.objects.get(title=title)
            except Order.DoesNotExist:
                continue
            OrderFile.objects.create(order=order, file=f"order_files/{filename}", description=desc)

    def _print_summary(self):
        self.stdout.write("\n" + "=" * 60)
        self.stdout.write("DEMO DATA SUMMARY")
        self.stdout.write("=" * 60)

        for status_code, label in Order.Status.choices:
            count = Order.objects.filter(status=status_code).count()
            self.stdout.write(f"  {label:20s}: {count}")

        self.stdout.write("")
        paid = Payment.objects.filter(status=Payment.PaymentStatus.PAID).count()
        pending = Payment.objects.filter(status=Payment.PaymentStatus.PENDING).count()
        self.stdout.write(f"  Payments — Paid: {paid}, Pending: {pending}")
        self.stdout.write(f"  Order files : {OrderFile.objects.count()}")

    def _u(self, users, index):
        return users[index % len(users)] if users else None
