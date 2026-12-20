from django.contrib import admin
from .models import Company, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "location", "phone")
    list_filter = ("role",)
    search_fields = ("user__username", "user__email", "location", "skills")


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "employer", "location", "created_at")
    search_fields = ("name", "employer__username", "location")
