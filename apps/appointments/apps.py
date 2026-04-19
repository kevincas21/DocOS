from django.apps import AppConfig


class AppointmentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.appointments"

    def ready(self):
        # Register signal handlers
        from . import signals  # noqa: F401
