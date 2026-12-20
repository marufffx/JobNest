from django.contrib import admin
from .models import Job


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "company",
        "category",
        "location",
        "employment_type",
        "salary_min",
        "salary_max",
        "created_at",
    )
    list_filter = ("category", "employment_type", "experience_level")
    search_fields = ("title", "company__name", "location", "required_skills")
