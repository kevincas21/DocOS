"""Earnings serializers."""
from rest_framework import serializers

from .models import EarningsRecord


class EarningsRecordSerializer(serializers.ModelSerializer):
    clinic_name = serializers.CharField(source="clinic.name", read_only=True)
    clinic_color = serializers.CharField(source="clinic.color", read_only=True)
    patient_name = serializers.CharField(
        source="appointment.patient.full_name", read_only=True
    )
    service_name = serializers.CharField(
        source="appointment.service_name", read_only=True
    )

    class Meta:
        model = EarningsRecord
        fields = (
            "id",
            "appointment",
            "clinic",
            "clinic_name",
            "clinic_color",
            "patient_name",
            "service_name",
            "amount",
            "date",
            "created_at",
        )
        read_only_fields = fields
