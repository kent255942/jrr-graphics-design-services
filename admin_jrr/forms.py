from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User

from orders.models import Order


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={"placeholder": "Enter username"}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Enter password"}),
    )


class OrderCreateForm(forms.ModelForm):
    client = forms.ModelChoiceField(
        queryset=User.objects.filter(groups__name="Client").order_by("username"),
        empty_label="Select a client",
    )

    class Meta:
        model = Order
        fields = [
            "client", "title", "apparel_type", "quantity",
            "deadline", "design_notes",
        ]
        widgets = {
            "deadline": forms.DateInput(attrs={"type": "date"}),
            "design_notes": forms.Textarea(attrs={"rows": 4}),
        }


class OrderAssignForm(forms.Form):
    artist = forms.ModelChoiceField(
        queryset=User.objects.filter(groups__name="Graphic Artist").order_by(
            "username"
        ),
        empty_label="Select a graphic artist",
        label="Assign to Graphic Artist",
    )


class OrderStatusForm(forms.Form):
    status = forms.ChoiceField(choices=Order.Status.choices)
