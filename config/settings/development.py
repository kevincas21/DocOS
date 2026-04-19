"""Development settings."""
from .base import *  # noqa

DEBUG = True
ALLOWED_HOSTS = ["*"]

# Relax CORS in dev
CORS_ALLOW_ALL_ORIGINS = True

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
