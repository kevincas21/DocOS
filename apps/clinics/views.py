"""Clinic views."""
from datetime import timedelta
from decimal import Decimal

from django.db.models import Sum, Count, Q
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.core.permissions import IsOwner

from .models import Clinic
from .serializers import ClinicSerializer, ClinicStatsSerializer


class ClinicViewSet(viewsets.ModelViewSet):
    """CRUD for the doctor's clinics."""

    serializer_class = ClinicSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        user = self.request.user
        # List view only returns active clinics by default (soft delete).
        qs = Clinic.objects.filter(doctor=user)
        if self.action == "list":
            qs = qs.filter(is_active=True)
        return qs.order_by("name")

    def perform_create(self, serializer):
        serializer.save(doctor=self.request.user)

    def destroy(self, request, *args, **kwargs):
        """Soft-delete: just flip is_active=False."""
        clinic = self.get_object()
        clinic.is_active = False
        clinic.save(update_fields=["is_active", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)

    # ────────────────────────────────────────────────────────────
    # Stats
    # ────────────────────────────────────────────────────────────
    @action(detail=True, methods=["get"], url_path="stats")
    def stats(self, request, pk=None):
        """KPIs for a single clinic."""
        from apps.earnings.models import EarningsRecord
        from apps.appointments.models import Appointment

        clinic = self.get_object()
        today = timezone.localdate()
        month_start = today.replace(day=1)

        # Monthly earnings
        monthly_earnings = (
            EarningsRecord.objects
            .filter(clinic=clinic, date__gte=month_start, date__lte=today)
            .aggregate(total=Sum("amount"))["total"] or Decimal("0")
        )

        # Today earnings
        today_earnings = (
            EarningsRecord.objects
            .filter(clinic=clinic, date=today)
            .aggregate(total=Sum("amount"))["total"] or Decimal("0")
        )

        # Sessions today — completed + in_progress + scheduled on this date
        sessions_today = Appointment.objects.filter(
            clinic=clinic,
            scheduled_at__date=today,
        ).count()

        # Goal progress
        monthly_goal = clinic.monthly_goal or Decimal("0")
        if monthly_goal > 0:
            goal_progress_pct = (
                (monthly_earnings / monthly_goal) * Decimal("100")
            ).quantize(Decimal("0.01"))
        else:
            goal_progress_pct = Decimal("0")

        # Weekly breakdown (last 7 days inclusive)
        weekly = []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            amount = (
                EarningsRecord.objects
                .filter(clinic=clinic, date=day)
                .aggregate(total=Sum("amount"))["total"] or Decimal("0")
            )
            weekly.append({"date": day.isoformat(), "earnings": str(amount)})

        payload = {
            "monthly_earnings": str(monthly_earnings),
            "today_earnings": str(today_earnings),
            "sessions_today": sessions_today,
            "monthly_goal": str(monthly_goal),
            "goal_progress_pct": str(goal_progress_pct),
            "weekly_breakdown": weekly,
        }
        return Response(payload)
