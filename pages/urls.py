from django.urls import path
from . import views

app_name = "pages"

urlpatterns = [
    path("help/", views.help_center, name="help"),
    path("faqs/", views.faqs, name="faqs"),
    path("contact/", views.contact_us, name="contact_us"),
    path("privacy-policy/", views.privacy_policy, name="privacy"),
    path("terms-and-conditions/", views.terms_conditions, name="terms"),
    path("return-policy/", views.return_policy, name="returns"),
]