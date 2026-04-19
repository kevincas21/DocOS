"""Clinic model — each clinic a doctor is affiliated with."""
from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

CONSULTATION_DAY_CHOICES = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]


class Clinic(models.Model):
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="clinics",
    )
    name = models.CharField(max_length=160)
    address = models.CharField(max_length=255, blank=True)
    consultation_days = models.JSONField(
        default=list,
        help_text='Ej. ["Lun", "Mié", "Vie"]',
    )
    monthly_goal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Meta de ingresos mensuales del doctor en esta clínica.",
    )
    production_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=50,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("100"))],
        help_text="% del total facturado que recibe el doctor.",
    )
    color = models.CharField(
        max_length=9,
        default="#3B82F6",
        help_text="Color hex (#RRGGBB) usado por la UI.",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)
        indexes = [
            models.Index(fields=["doctor", "is_active"]),
        ]

    def __str__(self):
        return self.name
