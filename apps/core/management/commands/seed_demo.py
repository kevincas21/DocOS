"""
Populate the database with realistic demo data.

Usage:
    python manage.py seed_demo
    python manage.py seed_demo --reset     # wipe the demo doctor first
"""
import random
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.appointments.models import Appointment, AppointmentSource, AppointmentStatus
from apps.clinics.models import Clinic
from apps.patients.models import Patient

User = get_user_model()

DEMO_EMAIL = "demo@docos.app"
DEMO_PASSWORD = "demo12345"

CLINICS = [
    {
        "name": "Centro Médico Plaza",
        "address": "Av. Independencia 123, Santo Domingo",
        "consultation_days": ["Lun", "Mié", "Vie"],
        "monthly_goal": Decimal("350000.00"),
        "production_percentage": Decimal("60.00"),
        "color": "#3B82F6",
    },
    {
        "name": "Clínica Santa María",
        "address": "C/ Duarte 45, Santiago",
        "consultation_days": ["Mar", "Jue"],
        "monthly_goal": Decimal("220000.00"),
        "production_percentage": Decimal("55.00"),
        "color": "#10B981",
    },
    {
        "name": "Hospital Los Jardines",
        "address": "Av. 27 de Febrero 890, Santo Domingo",
        "consultation_days": ["Sáb"],
        "monthly_goal": Decimal("120000.00"),
        "production_percentage": Decimal("50.00"),
        "color": "#F59E0B",
    },
]

PATIENTS = [
    ("Carlos", "Ramírez"), ("María", "González"), ("José", "Fernández"),
    ("Ana", "Martínez"), ("Luis", "Rodríguez"), ("Laura", "Pérez"),
    ("Pedro", "Sánchez"), ("Isabela", "Torres"), ("Miguel", "Castillo"),
    ("Sofía", "Rosario"), ("Juan", "Núñez"), ("Elena", "Jiménez"),
    ("Rafael", "Mejía"), ("Patricia", "De los Santos"), ("Andrés", "Peña"),
    ("Carolina", "Vásquez"), ("Diego", "Batista"), ("Natalia", "Hernández"),
]

SERVICES = [
    ("Consulta General", Decimal("1500")),
    ("Seguimiento", Decimal("1000")),
    ("Primera Consulta", Decimal("2500")),
    ("Control", Decimal("1200")),
    ("Chequeo Especializado", Decimal("3500")),
]

STATUSES_WEIGHTED = [
    (AppointmentStatus.COMPLETED, 55),
    (AppointmentStatus.SCHEDULED, 18),
    (AppointmentStatus.CONFIRMED, 12),
    (AppointmentStatus.NO_SHOW, 7),
    (AppointmentStatus.CANCELLED, 5),
    (AppointmentStatus.IN_PROGRESS, 3),
]


def weighted_choice(pairs):
    values, weights = zip(*pairs)
    return random.choices(values, weights=weights, k=1)[0]


class Command(BaseCommand):
    help = "Seed the database with a demo doctor, clinics, patients and appointments."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete the demo doctor (and all cascaded data) before seeding.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(42)

        if options["reset"]:
            User.objects.filter(email=DEMO_EMAIL).delete()
            self.stdout.write(self.style.WARNING(
                f"Deleted existing demo user {DEMO_EMAIL}"
            ))

        doctor, created = User.objects.get_or_create(
            email=DEMO_EMAIL,
            defaults={
                "first_name": "Demo",
                "last_name": "Doctor",
                "specialty": "Medicina Interna",
                "phone": "+1 809 555 0199",
                "timezone": "America/Santo_Domingo",
            },
        )
        if created:
            doctor.set_password(DEMO_PASSWORD)
            doctor.save()
            self.stdout.write(self.style.SUCCESS(
                f"Created doctor: {DEMO_EMAIL} / {DEMO_PASSWORD}"
            ))
        else:
            self.stdout.write(f"Using existing doctor: {DEMO_EMAIL}")

        # ── Clinics ──────────────────────────────────────────────
        clinics = []
        for cfg in CLINICS:
            clinic, _ = Clinic.objects.update_or_create(
                doctor=doctor,
                name=cfg["name"],
                defaults=cfg,
            )
            clinics.append(clinic)
        self.stdout.write(f"Clinics: {len(clinics)}")

        # ── Patients ─────────────────────────────────────────────
        patients = []
        for i, (first, last) in enumerate(PATIENTS):
            p, _ = Patient.objects.update_or_create(
                doctor=doctor,
                first_name=first,
                last_name=last,
                defaults={
                    "phone": f"+1 809 555 {1000 + i:04d}",
                    "email": f"{first.lower()}.{last.lower().replace(' ', '')}@example.com",
                    "notes": "",
                },
            )
            patients.append(p)
        self.stdout.write(f"Patients: {len(patients)}")

        # ── Appointments (past 45 days + next 14 days) ───────────
        now = timezone.now()
        created_count = 0
        for days_offset in range(-45, 15):
            day = now + timedelta(days=days_offset)
            # 0-4 appointments per day, more on weekdays
            n = random.randint(0, 4) if day.weekday() < 5 else random.randint(0, 2)
            for _ in range(n):
                clinic = random.choice(clinics)
                patient = random.choice(patients)
                service_name, fee = random.choice(SERVICES)
                hour = random.randint(8, 18)
                minute = random.choice([0, 15, 30, 45])
                scheduled = day.replace(hour=hour, minute=minute, second=0, microsecond=0)

                # Choose status: future → scheduled/confirmed only
                if scheduled > now:
                    status = random.choices(
                        [AppointmentStatus.SCHEDULED, AppointmentStatus.CONFIRMED],
                        weights=[65, 35],
                    )[0]
                else:
                    status = weighted_choice(STATUSES_WEIGHTED)

                risk = random.randint(0, 100) if status in (
                    AppointmentStatus.SCHEDULED, AppointmentStatus.CONFIRMED
                ) else 0

                Appointment.objects.create(
                    doctor=doctor,
                    patient=patient,
                    clinic=clinic,
                    service_name=service_name,
                    service_fee=fee,
                    scheduled_at=scheduled,
                    duration_minutes=random.choice([20, 30, 45, 60]),
                    status=status,
                    source=random.choice(list(AppointmentSource.values)),
                    no_show_risk_score=risk,
                    notes="",
                )
                created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Created {created_count} appointments."
        ))
        self.stdout.write(self.style.SUCCESS(
            "\n✔ Demo data seeded successfully.\n"
            f"  Login:    {DEMO_EMAIL}\n"
            f"  Password: {DEMO_PASSWORD}"
        ))
