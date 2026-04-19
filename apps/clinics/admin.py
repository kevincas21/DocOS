from django.contrib import admin

from .models import Clinic


@admin.register(Clinic)
class ClinicAdmin(admin.ModelAdmin):
    list_display = ("name", "doctor", "production_percentage", "monthly_goal", "is_active")
    list_filter = ("is_active", "doctor")
    search_fields = ("name", "address", "doctor__email")
