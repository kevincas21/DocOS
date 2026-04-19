import django_filters as filters

from .models import EarningsRecord


class EarningsFilter(filters.FilterSet):
    clinic = filters.NumberFilter(field_name="clinic_id")
    date_from = filters.DateFilter(field_name="date", lookup_expr="gte")
    date_to = filters.DateFilter(field_name="date", lookup_expr="lte")

    class Meta:
        model = EarningsRecord
        fields = ["clinic", "date_from", "date_to"]
