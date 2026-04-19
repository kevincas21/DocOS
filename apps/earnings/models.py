"""EarningsRecord — one row per completed appointment."""
from django.conf import settings
from django.db import models


class EarningsRecord(models.Model):
    appointment = models.OneToOneField(
        "appointments.Appointment",
        on_delete=models.CASCADE,
        related_name="earnings_record",
    )
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="earnings_records",
    )
    clinic = models.ForeignKey(
        "clinics.Clinic",
        on_delete=models.PROTECT,
        related_name="earnings_records",
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-date", "-created_at")
        indexes = [
            models.Index(fields=["doctor", "date"]),
            models.Index(fields=["clinic", "date"]),
        ]

    def __str__(self):
        return f"{self.date} — {self.clinic} — {self.amount}"
