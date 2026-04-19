"""Dashboard endpoint — consolidated KPIs for the landing screen."""
from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Q, Sum
from django.utils import timezone
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.appointments.models import Appointment, AppointmentStatus
from apps.appointments.serializers import AppointmentMiniSerializer
from apps.clinics.models import Clinic
from apps.earnings.models import EarningsRecord


class DashboardView(APIView):
    """GET /api/v1/dashboard/ — consolidated payload."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        today = timezone.localdate()
        week_start = today - timedelta(days=today.weekday())

        # ── Appointments today ───────────────────────────────────
        today_qs = Appointment.objects.filter(
            doctor=user, scheduled_at__date=today
        )
        status_counts = today_qs.aggregate(
            total=Count("id"),
            completed=Count("id", filter=Q(status=AppointmentStatus.COMPLETED)),
            in_progress=Count("id", filter=Q(status=AppointmentStatus.IN_PROGRESS)),
            pending=Count(
                "id",
                filter=Q(status__in=[
                    AppointmentStatus.SCHEDULED,
                    AppointmentStatus.CONFIRMED,
                ]),
            ),
        )

        # ── High risk appointments (future, risk > 40) ───────────
        high_risk_qs = (
            Appointment.objects
            .filter(
                doctor=user,
                scheduled_at__gte=timezone.now(),
                no_show_risk_score__gt=40,
                status__in=[
                    AppointmentStatus.SCHEDULED,
                    AppointmentStatus.CONFIRMED,
                ],
            )
            .select_related("patient", "clinic")
            .order_by("-no_show_risk_score", "scheduled_at")[:10]
        )

        # ── Earnings aggregates ──────────────────────────────────
        earnings_today = (
            EarningsRecord.objects
            .filter(doctor=user, date=today)
            .aggregate(s=Sum("amount"))["s"] or Decimal("0")
        )
        earnings_this_week = (
            EarningsRecord.objects
            .filter(doctor=user, date__gte=week_start, date__lte=today)
            .aggregate(s=Sum("amount"))["s"] or Decimal("0")
        )

        # ── Per-clinic breakdown for today ───────────────────────
        clinics_today = []
        for clinic in Clinic.objects.filter(doctor=user, is_active=True):
            c_today_earnings = (
                EarningsRecord.objects
                .filter(doctor=user, clinic=clinic, date=today)
                .aggregate(s=Sum("amount"))["s"] or Decimal("0")
            )
            sessions = Appointment.objects.filter(
                doctor=user, clinic=clinic, scheduled_at__date=today
            ).count()
            if c_today_earnings == 0 and sessions == 0:
                continue
            clinics_today.append({
                "clinic_id": clinic.id,
                "clinic_name": clinic.name,
                "clinic_color": clinic.color,
                "today_earnings": str(c_today_earnings),
                "sessions": sessions,
            })

        # ── Revenue last 7 days ──────────────────────────────────
        seven_ago = today - timedelta(days=6)
        per_day = {
            r["date"]: r["total"]
            for r in EarningsRecord.objects
            .filter(doctor=user, date__gte=seven_ago, date__lte=today)
            .values("date")
            .annotate(total=Sum("amount"))
        }
        revenue_last_7_days = []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            amount = per_day.get(day, Decimal("0")) or Decimal("0")
            revenue_last_7_days.append(
                {"date": day.isoformat(), "amount": str(amount)}
            )

        return Response({
            "appointments_today": {
                "total": status_counts["total"] or 0,
                "completed": status_counts["completed"] or 0,
                "pending": status_counts["pending"] or 0,
                "in_progress": status_counts["in_progress"] or 0,
            },
            "high_risk_appointments": AppointmentMiniSerializer(
                high_risk_qs, many=True
            ).data,
            "earnings_today": str(earnings_today),
            "earnings_this_week": str(earnings_this_week),
            "clinics_today": clinics_today,
            "revenue_last_7_days": revenue_last_7_days,
        })
