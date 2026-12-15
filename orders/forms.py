
from django import forms
from .models import Order


class OrderCreateForm(forms.ModelForm):

    save_address = forms.BooleanField(
        required=False,
        initial=True,
        label="Save this address to my profile for next time",
    )

    class Meta:
        model = Order
        fields = [
            "full_name",
            "email",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "postal_code",
            "phone",
        ]


class OrderStatusUpdateForm(forms.ModelForm):

    class Meta:
        model = Order
        fields = ["status"]
