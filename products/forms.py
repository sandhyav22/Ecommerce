
from django import forms
from .models import ProductReview


class ProductReviewForm(forms.ModelForm):

    class Meta:
        model = ProductReview
        fields = ["name", "rating", "comment"]

        widgets = {
            "rating": forms.Select(
                choices=[
                    (i, f"{i} star{'s' if i != 1 else ''}")
                    for i in range(1, 6)
                ]
            ),
        }
