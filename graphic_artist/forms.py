from django import forms
from django.contrib.auth.forms import AuthenticationForm

from orders.models import Order


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={"placeholder": "Enter username"}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Enter password"}),
    )


class OrderCompleteForm(forms.Form):
    status = forms.ChoiceField(
        choices=[
            (Order.Status.IN_DESIGN, "In Design"),
            (Order.Status.COMPLETED, "Completed"),
        ],
    )
