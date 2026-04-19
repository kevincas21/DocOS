"""Appointment views."""
from rest_framework import viewsets, permissions, filters as drf_filters
from django_filters.rest_framework import DjangoFilterBackend

from apps.core.permissions import IsOwner

from .filters import AppointmentFilter
from .models import Appointment
from .serializers import AppointmentSerializer


class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    filter_backends = [DjangoFilterBackend, drf_filters.OrderingFilter]
    filterset_class = AppointmentFilter
    ordering_fields = ["scheduled_at", "created_at", "no_show_risk_score"]
    ordering = ["-scheduled_at"]

    def get_queryset(self):
        return (
            Appointment.objects
            .filter(doctor=self.request.user)
            .select_related("patient", "clinic")
        )

    def perform_create(self, serializer):
        serializer.save(doctor=self.request.user)
