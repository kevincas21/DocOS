from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "scheduled_at",
        "patient",
        "clinic",
        "status",
        "service_fee",
        "doctor_earnings",
        "no_show_risk_score",
    )
    list_filter = ("status", "source", "clinic", "doctor")
    search_fields = ("patient__first_name", "patient__last_name", "service_name")
    date_hierarchy = "scheduled_at"
    autocomplete_fields = ("patient", "clinic")
