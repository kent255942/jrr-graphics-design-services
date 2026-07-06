from django import forms
from django.contrib.auth.forms import AuthenticationForm

from orders.models import Payment


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={"placeholder": "Enter username"}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Enter password"}),
    )


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["type", "amount", "reference_number"]
        widgets = {
            "reference_number": forms.TextInput(
                attrs={"placeholder": "GCash reference (if applicable)"},
            ),
        }

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount <= 0:
            raise forms.ValidationError("Amount must be greater than zero.")
        return amount
