# Doc OS — Backend

SaaS multi-tenant para médicos: gestión de múltiples afiliaciones a clínicas y
seguimiento de ingresos por cita.

**Stack:** Python 3.12 · Django 5 · DRF · PostgreSQL · SimpleJWT · Celery · Redis

---

## 🚀 Instalación en 5 pasos (Docker)

```bash
# 1. Clonar y entrar al directorio
git clone <repo-url> doc_os && cd doc_os

# 2. Copiar variables de entorno
cp .env.example .env

# 3. Levantar stack completo (postgres + redis + web + celery)
docker compose up -d --build

# 4. Aplicar migraciones (la primera vez)
docker compose exec web python manage.py migrate

# 5. Cargar datos demo + crear superusuario
docker compose exec web python manage.py seed_demo
docker compose exec web python manage.py createsuperuser
```

API disponible en **http://localhost:8000/api/v1/**
Swagger en **http://localhost:8000/api/docs/**
Admin en **http://localhost:8000/admin/**

**Credenciales demo:**
- Email: `demo@docos.app`
- Contraseña: `demo12345`

---

## 🧪 Instalación local (sin Docker)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env         # apunta POSTGRES_HOST a localhost
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

En otra terminal, levanta Celery:

```bash
celery -A config worker -l info
```

---

## 📚 Endpoints principales

| Grupo           | Ruta                                      |
|-----------------|-------------------------------------------|
| **Auth**        | `POST /api/v1/auth/register/`             |
|                 | `POST /api/v1/auth/token/`                |
|                 | `POST /api/v1/auth/token/refresh/`        |
|                 | `GET /api/v1/auth/me/`                    |
| **Clínicas**    | `GET/POST /api/v1/clinics/`               |
|                 | `GET /api/v1/clinics/{id}/stats/`         |
| **Pacientes**   | `GET/POST /api/v1/patients/`              |
| **Citas**       | `GET/POST /api/v1/appointments/`          |
| **Ingresos**    | `GET /api/v1/earnings/`                   |
|                 | `GET /api/v1/earnings/summary/`           |
| **Dashboard**   | `GET /api/v1/dashboard/`                  |

Todos los endpoints (excepto `register/` y `token/`) requieren header:
```
Authorization: Bearer <access_token>
```

---

## 🔑 Flujo de autenticación

```bash
# Login
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@docos.app","password":"demo12345"}'

# Response: {"access":"<jwt>","refresh":"<jwt>"}

# Llamada autenticada
curl http://localhost:8000/api/v1/dashboard/ \
  -H "Authorization: Bearer <access>"
```

---

## 📦 Estructura

```
doc_os/
├── config/                 Django project (settings split, urls, celery, wsgi)
├── apps/
│   ├── core/               Permisos compartidos + management commands
│   ├── users/              User (email login) + auth endpoints
│   ├── clinics/            Clinic + /stats/
│   ├── patients/           Patient + historial de citas
│   ├── appointments/       Appointment + signals (auto-earnings)
│   ├── earnings/           EarningsRecord + /summary/
│   └── dashboard/          Vista consolidada
├── requirements.txt
├── docker-compose.yml
├── Dockerfile
└── .env.example
```

---

## 🔒 Reglas de negocio clave

- **Ownership estricto:** cada queryset filtra por `request.user` — un doctor
  nunca ve datos de otro.
- **Auto-earnings:** al guardar una `Appointment` con `status=completed`, el
  campo `doctor_earnings` se calcula como
  `service_fee × clinic.production_percentage / 100` y se crea su
  `EarningsRecord` correspondiente (vía `post_save` signal).
- **Reversión:** si una cita completada pasa a otro estado, su
  `EarningsRecord` se elimina automáticamente.
- **Soft delete** en clínicas: `DELETE /clinics/{id}/` marca
  `is_active=False` en vez de borrar.
- **no_show_risk_score** es escribible vía `PATCH` — el módulo de IA lo
  alimenta sin restricciones.

---

## 🛠️ Comandos útiles

```bash
# Reset + reseed
docker compose exec web python manage.py seed_demo --reset

# Ver logs
docker compose logs -f web
docker compose logs -f celery

# Shell Django
docker compose exec web python manage.py shell

# Tests (cuando los agregues)
docker compose exec web python manage.py test
```
