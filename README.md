# E-Learning Platform API

A Django REST Framework backend for an online learning platform. Three user
roles (`student` / `instructor` / `admin`), JWT authentication, and OpenAPI
documentation through `drf-spectacular`.

## Features

- **Roles**: `student`, `instructor`, `admin` (custom `User` extending
  `AbstractUser`).
- **JWT auth** via `djangorestframework-simplejwt`.
- **UUID primary keys** for `Course` and `Lesson` (PostgreSQL-friendly).
- **Domain models**: `Course`, `Lesson` (ordered, with optional video URL and
  JSON resources field), `Enrollment` (unique per student/course).
- **Permissions**: `IsAdmin`, `IsInstructor`, `IsStudent` enforced at the
  view layer.
- **OpenAPI**: Swagger UI at `/api/docs/`, schema at `/api/schema/`.

## Models

```text
User (AbstractUser)
  └─ role: student | instructor | admin

Course (uuid)
  ├─ title, description, price, category
  └─ instructor -> User(role=instructor)

Lesson (uuid)
  ├─ course -> Course
  ├─ title, content, video_url, resources (JSON), order
  └─ Meta: ordering = ['order']

Enrollment
  ├─ student -> User(role=student)
  ├─ course -> Course
  └─ Meta: unique_together = ('student', 'course')
```

## Endpoints

| Method | URL                                  | Auth                 | Action                       |
| ------ | ------------------------------------ | -------------------- | ---------------------------- |
| `POST` | `/api/auth/register/`                | Public               | Register a new user          |
| `POST` | `/api/auth/login/`                   | Public               | Obtain JWT pair              |
| `POST` | `/api/auth/login/refresh/`           | Public               | Refresh access token         |
| `GET`  | `/api/auth/users/`                   | Authenticated        | List users                   |
| `GET`  | `/api/auth/courses/`                 | Public               | List courses (filter/search) |
| `POST` | `/api/auth/courses/`                 | Instructor           | Create a course              |
| `GET`  | `/api/auth/enrollments/`             | Student / Instructor | List enrollments             |
| `POST` | `/api/auth/enrollments/`             | Student              | Enroll in a course           |
| `GET`  | `/api/docs/`                         | Public               | Swagger UI                   |

## Tech stack

- Python 3.10+
- Django 5.2 + DRF 3.16
- `djangorestframework-simplejwt` 5.5
- `drf-spectacular` (OpenAPI 3)
- `django-filter`
- PostgreSQL (`psycopg2-binary`)

## Setup

```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # set SECRET_KEY and DB credentials
python manage.py migrate
python manage.py runserver
```

Swagger UI: <http://127.0.0.1:8000/api/docs/>

## Configuration

All sensitive settings are read from environment variables. See
[`.env.example`](.env.example) for the full list (`SECRET_KEY`, `DEBUG`,
`ALLOWED_HOSTS`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`).

## Project structure

```text
e-learning-platform/
├── elearning/             # Django project (settings, urls)
├── courses/               # Single app: models, serializers, views, permissions
│   ├── models.py          # User, Course, Lesson, Enrollment
│   ├── serializers.py
│   ├── views.py
│   ├── permissions.py     # IsAdmin / IsInstructor / IsStudent
│   ├── urls.py
│   └── migrations/
└── manage.py
```
