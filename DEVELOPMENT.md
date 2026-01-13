# Development Guide

Complete guide for developing with this Django project template.

## Project Architecture

This project follows a layered architecture pattern for clean separation of concerns:

```
Request → View (Controller) → Service (Business Logic) → Repository (Data Access) → Database
Response ← Serializer ← Service ← Repository
```

### Layer Responsibilities

- **Views/Controllers** (`views.py`): Handle HTTP requests/responses, call services
- **Services** (`services.py`): Implement business logic, validation, coordination
- **Repositories** (`repositories.py`): Handle all database operations
- **Models** (`models.py`): Define ORM models and database schema
- **Serializers** (`serializers.py`): Validate and transform data for API

## Setup for Development

### 1. Initial Setup with Makefile

```bash
# Install dependencies and initialize project
make install

# Create .env from example
cp .env.example .env

# Run migrations
make migrate

# Create superuser
make createsuperuser

# Start development server
make dev
```

### 2. Using Docker for Development

```bash
# Start all services
docker-compose -f docker-compose.dev.yml up -d

# Create superuser
docker-compose -f docker-compose.dev.yml exec web python manage.py createsuperuser

# View logs
docker-compose -f docker-compose.dev.yml logs -f web

# Run migrations
docker-compose -f docker-compose.dev.yml exec web python manage.py migrate
```

## Code Organization

### Example: Users App Structure

```
apps/users/
├── migrations/           # Database migrations
├── __init__.py
├── admin.py             # Admin interface configuration
├── apps.py              # App configuration
├── models.py            # ORM models
├── serializers.py       # DRF serializers for validation & transformation
├── repositories.py      # Data access layer
├── services.py          # Business logic layer
├── views.py             # API endpoints (controllers)
├── urls.py              # URL routing
└── tasks.py             # Celery async tasks
```

## Working with Layers

### Adding a New Feature

Let's add a "bulk update users" feature:

#### 1. Add Repository Method

```python
# apps/users/repositories.py
@staticmethod
def bulk_update(user_ids: List[int], data: dict) -> List[User]:
    """Bulk update multiple users."""
    users = User.objects.filter(id__in=user_ids)
    for key, value in data.items():
        if hasattr(User, key):
            setattr(User, key, value)
    users.bulk_update([users], [key for key in data.keys()])
    return list(users)
```

#### 2. Add Service Method

```python
# apps/users/services.py
def bulk_update_users(self, user_ids: List[int], update_data: dict) -> List[User]:
    """Bulk update users with validation."""
    # Validate user IDs exist
    if not user_ids:
        raise ValidationException("No user IDs provided")

    # Validate update data
    if not update_data:
        raise ValidationException("No update data provided")

    users = UserRepository.bulk_update(user_ids, update_data)
    logger.info(f"Bulk updated {len(users)} users")
    return users
```

#### 3. Add View Endpoint

```python
# apps/users/views.py
@action(detail=False, methods=["post"])
def bulk_update(self, request):
    """Bulk update multiple users."""
    user_ids = request.data.get("user_ids", [])
    update_data = request.data.get("data", {})

    users = self.service.bulk_update_users(user_ids, update_data)
    serializer = UserListSerializer(users, many=True)
    return Response(serializer.data)
```

## Code Quality

### Format Code

```bash
# Format all Python files
make format
# or
black .

# Format specific file
black apps/users/models.py
```

### Lint Code

```bash
# Check for style issues
make lint
# or
ruff check . --fix

# Check without fixing
ruff check .
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pip install pre-commit
pre-commit install

# Run hooks manually
pre-commit run --all-files
```

## Testing

### Running Tests

```bash
# Run all tests
make test
# or
python manage.py test

# Run specific app tests
python manage.py test apps.users

# Run specific test file
python manage.py test apps.users.tests.test_models

# Run with coverage
coverage run --source='apps' manage.py test
coverage report
coverage html  # generates HTML report in htmlcov/
```

### Writing Tests

```python
# tests/apps/test_users.py
from django.test import TestCase
from apps.users.models import User
from apps.users.services import UserService
from core.exceptions import ValidationException

class UserServiceTestCase(TestCase):
    """Test cases for UserService."""

    def setUp(self):
        self.service = UserService()

    def test_register_user_success(self):
        """Test successful user registration."""
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "secure_password123",
        }
        user = self.service.register_user(user_data)
        self.assertEqual(user.email, "test@example.com")

    def test_register_user_invalid_email(self):
        """Test registration with invalid email."""
        user_data = {
            "username": "testuser",
            "email": "invalid-email",
            "password": "secure_password123",
        }
        with self.assertRaises(ValidationException):
            self.service.register_user(user_data)
```

## Logging

### Using the Logger

```python
from core.logging import logger

# Info level
logger.info("User logged in", extra={"user_id": 123})

# Warning level
logger.warning("Invalid login attempt", extra={"ip": "192.168.1.1"})

# Error level
logger.error("Failed to process payment", extra={"order_id": 456})

# Exception with traceback
try:
    result = 1 / 0
except ZeroDivisionError:
    logger.exception("Math error occurred")

# Debug level
logger.debug("Processing user data", extra={"data": user_data})
```

### Log Files

```
logs/
├── app_2024-01-15.log           # General app logs
├── errors_2024-01-15.log        # Error logs only
└── structured_2024-01-15.jsonl  # JSON structured logs
```

## Exception Handling

### Using Custom Exceptions

```python
from core.exceptions import (
    ValidationException,
    NotFoundException,
    ConflictException,
    AuthenticationException,
)

# Validation error (400)
if not email:
    raise ValidationException(
        message="Email is required",
        details={"field": "email"}
    )

# Not found error (404)
if not user:
    raise NotFoundException(
        message="User not found",
        details={"user_id": user_id}
    )

# Conflict error (409)
if user_exists:
    raise ConflictException(
        message="User already exists",
        details={"field": "email"}
    )

# Authentication error (401)
if not token:
    raise AuthenticationException(
        message="Token required"
    )
```

## Database Operations

### Migrations

```bash
# Create migrations after model changes
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Check migration status
python manage.py showmigrations

# Rollback to previous migration
python manage.py migrate apps.users 0001_initial

# Create empty migration
python manage.py makemigrations --empty users --name migration_name
```

### Database Shell

```bash
# Access database shell (PostgreSQL)
python manage.py dbshell

# Example queries
SELECT * FROM users;
SELECT COUNT(*) FROM users WHERE is_active = true;
```

## Environment Configuration

### Development (.env)

```env
DEBUG=True
SECRET_KEY=your-dev-secret-key
ENVIRONMENT=development
LOG_LEVEL=DEBUG

DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

REDIS_URL=redis://localhost:6379/0
```

### Production (.env)

```env
DEBUG=False
SECRET_KEY=very-secure-random-key
ENVIRONMENT=production
LOG_LEVEL=INFO

DB_ENGINE=django.db.backends.postgresql
DB_NAME=prod_db
DB_USER=prod_user
DB_PASSWORD=secure_password
DB_HOST=prod-db-host
DB_PORT=5432

REDIS_URL=redis://prod-redis-host:6379/0
```

## Celery Tasks

### Creating Async Tasks

```python
# apps/users/tasks.py
from celery import shared_task
from core.logging import logger

@shared_task
def send_welcome_email(user_id: int):
    """Send welcome email asynchronously."""
    from apps.users.models import User

    try:
        user = User.objects.get(id=user_id)
        logger.info(f"Sending email to {user.email}")

        # Send email logic
        # send_mail(...)

        return {"status": "success"}
    except User.DoesNotExist:
        logger.error(f"User {user_id} not found")
        return {"status": "failed"}
```

### Calling Tasks

```python
# In views/services
from apps.users.tasks import send_welcome_email

# Async (non-blocking)
send_welcome_email.delay(user_id)

# Async with delay
send_welcome_email.apply_async((user_id,), countdown=60)

# Sync (for testing)
send_welcome_email(user_id)
```

## Useful Commands

```bash
# Django shell with context
make shell
# or
python manage.py shell

# Create superuser
make createsuperuser

# Django check for issues
python manage.py check
python manage.py check --deploy

# Show all URLs
python manage.py show_urls

# Generate secret key
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Database flush (DELETE ALL DATA)
python manage.py flush

# Collect static files
python manage.py collectstatic

# Clear cache
python manage.py clear_cache
```

## Troubleshooting

### Port Already in Use

```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

### Database Connection Error

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View PostgreSQL logs
docker-compose logs postgres
```

### Redis Connection Error

```bash
# Check if Redis is running
docker-compose ps redis

# Test Redis connection
redis-cli ping
```

### Import Errors

```bash
# Make sure __init__.py files exist in all packages
find . -type d -name "apps" -o -name "core" | xargs -I {} find {} -type d -exec touch {}/__init__.py \;

# Reinstall dependencies
pip install -r requirements.txt
```

## Performance Tips

1. **Use select_related for ForeignKey relationships**
   ```python
   User.objects.select_related('profile').all()
   ```

2. **Use prefetch_related for reverse relationships**
   ```python
   User.objects.prefetch_related('posts').all()
   ```

3. **Use only() and defer() to fetch specific fields**
   ```python
   User.objects.only('id', 'email').all()
   ```

4. **Add indexes to frequently queried fields**
   ```python
   class User(models.Model):
       email = models.EmailField(db_index=True)
   ```

5. **Use database transactions for atomic operations**
   ```python
   from django.db import transaction

   with transaction.atomic():
       user.save()
       profile.save()
   ```

## Git Workflow

```bash
# Create feature branch
git checkout -b feature/user-registration

# Make changes and format
black . && ruff check . --fix

# Commit changes
git add .
git commit -m "feat: add user registration endpoint"

# Push to remote
git push origin feature/user-registration

# Create pull request
```

## Additional Resources

- [Django Official Docs](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Loguru Documentation](https://loguru.readthedocs.io/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

For more questions, check relevant module docstrings and inline code comments.
