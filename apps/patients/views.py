"""Patient views."""
from django.db.models import Q
from rest_framework import viewsets, permissions, filters

from apps.core.permissions import IsOwner

from .models import Patient
from .serializers import PatientSerializer, PatientDetailSerializer


class PatientViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["first_name", "last_name", "phone", "email"]
    ordering_fields = ["last_name", "first_name", "created_at"]

    def get_queryset(self):
        return Patient.objects.filter(doctor=self.request.user)

    def get_serializer_class(self):
        if self.action == "retrieve":
            return PatientDetailSerializer
        return PatientSerializer

    def perform_create(self, serializer):
        serializer.save(doctor=self.request.user)
