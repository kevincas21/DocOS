"""Shared DRF permissions."""
from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """
    Grants access only if the object belongs to the requesting user.

    Expects the object to expose a `doctor` FK pointing to the owning user.
    For the User model itself we compare against `obj` directly.
    """

    message = "No tienes permiso para acceder a este recurso."

    def has_object_permission(self, request, view, obj):
        if obj is None:
            return False
        # Direct user objects
        if hasattr(obj, "pk") and obj.__class__.__name__ == "User":
            return obj.pk == request.user.pk
        # Owned objects via `doctor` FK
        owner = getattr(obj, "doctor", None)
        if owner is None:
            return False
        return owner.pk == request.user.pk
