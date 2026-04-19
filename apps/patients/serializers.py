"""Patient serializers."""
from rest_framework import serializers

from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = Patient
        fields = (
            "id",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "email",
            "date_of_birth",
            "notes",
            "created_at",
        )
        read_only_fields = ("id", "created_at", "full_name")


class PatientDetailSerializer(PatientSerializer):
    """Adds appointment history on the detail endpoint."""

    appointments = serializers.SerializerMethodField()

    class Meta(PatientSerializer.Meta):
        fields = PatientSerializer.Meta.fields + ("appointments",)

    def get_appointments(self, obj):
        # Imported locally to avoid circular imports.
        from apps.appointments.serializers import AppointmentMiniSerializer

        qs = obj.appointments.select_related("clinic").order_by("-scheduled_at")[:50]
        return AppointmentMiniSerializer(qs, many=True).data
