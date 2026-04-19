"""Clinic serializers."""
from rest_framework import serializers

from .models import Clinic


class ClinicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Clinic
        fields = (
            "id",
            "name",
            "address",
            "consultation_days",
            "monthly_goal",
            "production_percentage",
            "color",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_consultation_days(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Debe ser una lista de días.")
        allowed = {"Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"}
        invalid = [d for d in value if d not in allowed]
        if invalid:
            raise serializers.ValidationError(
                f"Días inválidos: {invalid}. Válidos: {sorted(allowed)}"
            )
        return value


class ClinicStatsSerializer(serializers.Serializer):
    """Response shape for /clinics/{id}/stats/ — docs only."""

    monthly_earnings = serializers.DecimalField(max_digits=12, decimal_places=2)
    today_earnings = serializers.DecimalField(max_digits=12, decimal_places=2)
    sessions_today = serializers.IntegerField()
    monthly_goal = serializers.DecimalField(max_digits=12, decimal_places=2)
    goal_progress_pct = serializers.DecimalField(max_digits=6, decimal_places=2)
    weekly_breakdown = serializers.ListField(child=serializers.DictField())
