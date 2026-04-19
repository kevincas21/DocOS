# config/settings/local.py
from .base import *  # noqa

DEBUG = True
ALLOWED_HOSTS = ["*"]
CORS_ALLOW_ALL_ORIGINS = True

# Override a SQLite para no necesitar Postgres
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# Celery eager = sin Redis
CELERY_TASK_ALWAYS_EAGER = True
CELERY_BROKER_URL = "memory://"