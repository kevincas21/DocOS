from django.contrib import admin

from .models import EarningsRecord


@admin.register(EarningsRecord)
class EarningsRecordAdmin(admin.ModelAdmin):
    list_display = ("date", "doctor", "clinic", "amount", "appointment")
    list_filter = ("clinic", "doctor", "date")
    date_hierarchy = "date"
    search_fields = ("appointment__patient__first_name", "appointment__patient__last_name")
    autocomplete_fields = ("appointment",)
