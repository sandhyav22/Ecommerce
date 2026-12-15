
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User, Profile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Additional Information", {
            "fields": ("phone",)
        }),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Additional Information", {
            "fields": ("phone",)
        }),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "phone",
        "address",
    )

    search_fields = (
        "user__username",
        "phone",
    )
