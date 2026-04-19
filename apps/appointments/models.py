"""Appointment model + status/source enums."""
from decimal import Decimal

from django.conf import settings
from django.db import models


class AppointmentStatus(models.TextChoices):
    SCHEDULED = "scheduled", "Agendada"
    CONFIRMED = "confirmed", "Confirmada"
    IN_PROGRESS = "in_progress", "En curso"
    COMPLETED = "completed", "Completada"
    NO_SHOW = "no_show", "No asistió"
    CANCELLED = "cancelled", "Cancelada"


class AppointmentSource(models.TextChoices):
    WEB = "web", "Web"
    VOICE_AGENT = "voice_agent", "Agente de voz"
    MANUAL = "manual", "Manual"


class Appointment(models.Model):
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="appointments",
    )
    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.PROTECT,
        related_name="appointments",
    )
    clinic = models.ForeignKey(
        "clinics.Clinic",
        on_delete=models.PROTECT,
        related_name="appointments",
    )

    service_name = models.CharField(max_length=160, default="Consulta General")
    service_fee = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    doctor_earnings = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="service_fee × (clinic.production_percentage / 100). "
                  "Se calcula al marcar la cita como completada.",
    )

    scheduled_at = models.DateTimeField(db_index=True)
    duration_minutes = models.PositiveIntegerField(default=30)

    status = models.CharField(
        max_length=20,
        choices=AppointmentStatus.choices,
        default=AppointmentStatus.SCHEDULED,
        db_index=True,
    )
    source = models.CharField(
        max_length=20,
        choices=AppointmentSource.choices,
        default=AppointmentSource.MANUAL,
    )
    no_show_risk_score = models.PositiveSmallIntegerField(
        default=0,
        help_text="0-100, lo llena el módulo IA.",
    )

    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-scheduled_at",)
        indexes = [
            models.Index(fields=["doctor", "scheduled_at"]),
            models.Index(fields=["doctor", "status"]),
            models.Index(fields=["clinic", "scheduled_at"]),
        ]

    def __str__(self):
        return f"{self.patient} — {self.scheduled_at:%Y-%m-%d %H:%M} ({self.status})"

    # ────────────────────────────────────────────────────────────
    def compute_doctor_earnings(self) -> Decimal:
        """service_fee × production_percentage / 100."""
        pct = self.clinic.production_percentage or Decimal("0")
        fee = self.service_fee or Decimal("0")
        return (fee * pct / Decimal("100")).quantize(Decimal("0.01"))

    def save(self, *args, **kwargs):
        """
        When the appointment transitions to `completed`, auto-compute
        doctor_earnings. Only writes when the value would actually change
        so we avoid noisy updates.
        """
        if self.status == AppointmentStatus.COMPLETED:
            expected = self.compute_doctor_earnings()
            if self.doctor_earnings != expected:
                self.doctor_earnings = expected
        super().save(*args, **kwargs)
