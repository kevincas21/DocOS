"""FilterSet for Appointment listings."""
import django_filters as filters

from .models import Appointment


class AppointmentFilter(filters.FilterSet):
    clinic = filters.NumberFilter(field_name="clinic_id")
    status = filters.CharFilter(field_name="status")
    date = filters.DateFilter(field_name="scheduled_at", lookup_expr="date")
    date_from = filters.DateFilter(field_name="scheduled_at", lookup_expr="date__gte")
    date_to = filters.DateFilter(field_name="scheduled_at", lookup_expr="date__lte")
    patient = filters.NumberFilter(field_name="patient_id")
    source = filters.CharFilter(field_name="source")
    min_risk = filters.NumberFilter(field_name="no_show_risk_score", lookup_expr="gte")

    class Meta:
        model = Appointment
        fields = [
            "clinic",
            "status",
            "date",
            "date_from",
            "date_to",
            "patient",
            "source",
            "min_risk",
        ]
