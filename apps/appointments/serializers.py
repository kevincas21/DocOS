"""Appointment serializers."""
from rest_framework import serializers

from apps.clinics.models import Clinic
from apps.patients.models import Patient

from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    clinic_name = serializers.CharField(source="clinic.name", read_only=True)
    clinic_color = serializers.CharField(source="clinic.color", read_only=True)

    class Meta:
        model = Appointment
        fields = (
            "id",
            "patient",
            "patient_name",
            "clinic",
            "clinic_name",
            "clinic_color",
            "service_name",
            "service_fee",
            "doctor_earnings",
            "scheduled_at",
            "duration_minutes",
            "status",
            "source",
            "no_show_risk_score",
            "notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "doctor_earnings",   # derived, written by model.save()
            "patient_name",
            "clinic_name",
            "clinic_color",
            "created_at",
            "updated_at",
        )

    # ── Ownership checks ───────────────────────────────────────
    def validate_patient(self, patient: Patient) -> Patient:
        user = self.context["request"].user
        if patient.doctor_id != user.id:
            raise serializers.ValidationError("El paciente no te pertenece.")
        return patient

    def validate_clinic(self, clinic: Clinic) -> Clinic:
        user = self.context["request"].user
        if clinic.doctor_id != user.id:
            raise serializers.ValidationError("La clínica no te pertenece.")
        return clinic


class AppointmentMiniSerializer(serializers.ModelSerializer):
    """Lightweight version used inside patient detail / dashboard."""

    clinic_name = serializers.CharField(source="clinic.name", read_only=True)
    clinic_color = serializers.CharField(source="clinic.color", read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)

    class Meta:
        model = Appointment
        fields = (
            "id",
            "patient_name",
            "clinic_name",
            "clinic_color",
            "service_name",
            "service_fee",
            "doctor_earnings",
            "scheduled_at",
            "status",
            "no_show_risk_score",
        )
