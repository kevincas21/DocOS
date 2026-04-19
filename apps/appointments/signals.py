"""Appointment signals — auto-create earnings records on completion."""
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Appointment, AppointmentStatus


@receiver(post_save, sender=Appointment)
def sync_earnings_record(sender, instance: Appointment, created, **kwargs):
    """
    Keep EarningsRecord in sync with appointment completion state.

    * status=completed → ensure an EarningsRecord exists with the current
      `doctor_earnings` value and `scheduled_at` date.
    * any other status → remove the orphan EarningsRecord if one existed
      (e.g. accidentally marked completed then reverted to cancelled).
    """
    # Local import to avoid circular dependency at app-loading time.
    from apps.earnings.models import EarningsRecord

    if instance.status == AppointmentStatus.COMPLETED:
        EarningsRecord.objects.update_or_create(
            appointment=instance,
            defaults={
                "doctor": instance.doctor,
                "clinic": instance.clinic,
                "amount": instance.doctor_earnings,
                "date": instance.scheduled_at.date(),
            },
        )
    else:
        EarningsRecord.objects.filter(appointment=instance).delete()
