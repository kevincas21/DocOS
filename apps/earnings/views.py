"""Earnings views."""
from datetime import timedelta
from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, permissions, filters as drf_filters
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.core.permissions import IsOwner

from .filters import EarningsFilter
from .models import EarningsRecord
from .serializers import EarningsRecordSerializer


class EarningsViewSet(viewsets.ReadOnlyModelViewSet):
    """Listing + aggregate summary for earnings."""

    serializer_class = EarningsRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    filter_backends = [DjangoFilterBackend, drf_filters.OrderingFilter]
    filterset_class = EarningsFilter
    ordering_fields = ["date", "amount"]
    ordering = ["-date"]

    def get_queryset(self):
        return (
            EarningsRecord.objects
            .filter(doctor=self.request.user)
            .select_related("clinic", "appointment", "appointment__patient")
        )

    # ────────────────────────────────────────────────────────────
    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        """
        Aggregated summary used by the dashboard / analytics UI.
        Respects any `clinic`/`date_from`/`date_to` query params.
        """
        qs = self.filter_queryset(self.get_queryset())
        today = timezone.localdate()
        week_start = today - timedelta(days=today.weekday())  # Mon
        month_start = today.replace(day=1)

        total_today = (
            qs.filter(date=today).aggregate(s=Sum("amount"))["s"] or Decimal("0")
        )
        total_this_week = (
            qs.filter(date__gte=week_start, date__lte=today)
            .aggregate(s=Sum("amount"))["s"] or Decimal("0")
        )
        total_this_month = (
            qs.filter(date__gte=month_start, date__lte=today)
            .aggregate(s=Sum("amount"))["s"] or Decimal("0")
        )

        by_clinic_raw = (
            qs.values("clinic_id", "clinic__name")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )
        by_clinic = [
            {
                "clinic_id": row["clinic_id"],
                "clinic_name": row["clinic__name"],
                "amount": str(row["total"] or Decimal("0")),
            }
            for row in by_clinic_raw
        ]

        # Daily series for the last 30 days
        thirty_ago = today - timedelta(days=29)
        per_day = {
            r["date"]: r["total"]
            for r in qs.filter(date__gte=thirty_ago, date__lte=today)
            .values("date")
            .annotate(total=Sum("amount"))
        }
        daily_last_30 = []
        for i in range(29, -1, -1):
            day = today - timedelta(days=i)
            amount = per_day.get(day, Decimal("0")) or Decimal("0")
            daily_last_30.append({"date": day.isoformat(), "amount": str(amount)})

        return Response({
            "total_today": str(total_today),
            "total_this_week": str(total_this_week),
            "total_this_month": str(total_this_month),
            "by_clinic": by_clinic,
            "daily_last_30": daily_last_30,
        })
