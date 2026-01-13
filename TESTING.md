# Testing Guide

## Quick Start Testing

### 1. Local Development (Without Docker)

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start development server
python manage.py runserver

# Access:
# - Web: http://localhost:8000
# - Admin: http://localhost:8000/admin
# - API: http://localhost:8000/api/users/
```

### 2. Docker Compose Testing

#### Development Environment

```bash
# Copy environment file
cp .env.example .env

# Build and start services
docker-compose -f docker-compose.dev.yml up -d

# Create superuser
docker-compose -f docker-compose.dev.yml exec web python manage.py createsuperuser

# View logs
docker-compose -f docker-compose.dev.yml logs -f web

# Run migrations
docker-compose -f docker-compose.dev.yml exec web python manage.py migrate

# Access:
# - Web: http://localhost:8000
# - Admin: http://localhost:8000/admin
# - PostgreSQL: localhost:5432
# - Redis: localhost:6379
```

#### Production Environment

```bash
# Build and start all services
docker-compose up -d

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Check status
docker-compose ps

# View logs
docker-compose logs -f web

# Stop services
docker-compose down

# Stop and remove volumes (CAREFUL - deletes data)
docker-compose down -v
```

## Testing Endpoints

### Using curl

```bash
# Health check
curl http://localhost:8000/health/

# List users (requires authentication)
curl -u username:password http://localhost:8000/api/users/

# Register new user
curl -X POST http://localhost:8000/api/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "email": "newuser@example.com",
    "password": "securepass123",
    "password_confirm": "securepass123"
  }'

# Get current user profile
curl -u username:password http://localhost:8000/api/users/me/

# Verify user
curl -X POST http://localhost:8000/api/users/1/verify/ \
  -u username:password
```

### Using Python

```python
import requests
from requests.auth import HTTPBasicAuth

# Register
response = requests.post(
    'http://localhost:8000/api/users/',
    json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'securepass123',
        'password_confirm': 'securepass123'
    }
)
print(response.json())

# Get users
response = requests.get(
    'http://localhost:8000/api/users/',
    auth=HTTPBasicAuth('username', 'password')
)
print(response.json())
```

## Running Tests

```bash
# Run all tests
python manage.py test

# Run specific test module
python manage.py test tests.apps.test_users_integration

# Run with verbosity
python manage.py test --verbosity=2

# Run with coverage
coverage run --source='apps' manage.py test
coverage report
coverage html  # View in htmlcov/index.html
```

## Code Quality Checks

```bash
# Format code with Black
black .

# Check with Ruff (linter)
ruff check .

# Fix auto-fixable issues with Ruff
ruff check . --fix

# Pre-commit checks
pre-commit run --all-files
```

## Testing Logging

```bash
# View application logs
tail -f logs/app_2024-01-15.log

# View error logs
tail -f logs/errors_2024-01-15.log

# View structured JSON logs
tail -f logs/structured_2024-01-15.jsonl
```

## Testing Database

### PostgreSQL (when using Docker)

```bash
# Access PostgreSQL shell
docker-compose exec postgres psql -U django_user -d django_db

# Example queries:
SELECT * FROM users;
SELECT COUNT(*) FROM users WHERE is_active = true;
\dt  # List all tables
```

### SQLite (local development)

```bash
# Access SQLite shell
python manage.py dbshell

# Example queries:
SELECT * FROM users;
SELECT COUNT(*) FROM users WHERE is_active = 1;
.tables
```

## Testing Redis Cache

```bash
# Access Redis shell (when using Docker)
docker-compose exec redis redis-cli

# Test commands:
PING
GET django_cache:*
KEYS *
FLUSHALL  # Clear cache
```

## Testing Celery Tasks

```bash
# Start Celery worker
celery -A core worker -l info

# Monitor Celery tasks
celery -A core events

# Test task
python manage.py shell
from apps.users.tasks import send_welcome_email
send_welcome_email.delay(user_id=1)
```

## Common Issues & Solutions

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>
```

### Database Connection Error

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View logs
docker-compose logs postgres

# Try to connect manually
psql -h localhost -U django_user -d django_db
```

### Redis Connection Error

```bash
# Check if Redis is running
docker-compose ps redis

# Test Redis
redis-cli -h localhost ping

# View logs
docker-compose logs redis
```

### Permission Denied

```bash
# Fix file permissions
docker-compose exec web chown -R appuser:appuser /app
```

### Out of Memory

```bash
# Clean up Docker
docker system prune -a

# Remove all containers
docker-compose down -v
```

## Performance Testing

### Load Testing with Apache Bench

```bash
# Install (if needed)
apt-get install apache2-utils

# Test endpoint
ab -n 1000 -c 10 http://localhost:8000/health/
```

### Database Query Performance

```bash
# Django Debug Toolbar (install separately)
pip install django-debug-toolbar

# View queries in development
# Each request will show total queries and execution time
```

## Continuous Integration Testing

### Pre-commit Hooks

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## Monitoring & Observability

### Application Logs

```
logs/
├── app_YYYY-MM-DD.log           # All logs
├── errors_YYYY-MM-DD.log        # Errors only
└── structured_YYYY-MM-DD.jsonl  # Structured JSON logs
```

### Docker Logs

```bash
# View logs from all services
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# Follow specific service
docker-compose logs -f web

# View last 100 lines
docker-compose logs --tail=100
```

## Testing Checklist

- [ ] Project structure is intact
- [ ] All dependencies install successfully
- [ ] Django migrations run without errors
- [ ] Superuser can be created
- [ ] Development server starts on port 8000
- [ ] Admin interface loads at /admin/
- [ ] API endpoints are accessible at /api/
- [ ] Health check endpoint works
- [ ] User registration works
- [ ] User login works
- [ ] Database queries execute without errors
- [ ] Logs are being written to files
- [ ] Docker containers start successfully
- [ ] Redis cache is working
- [ ] PostgreSQL connection is successful
- [ ] Celery tasks can be queued and executed
- [ ] Code formatting with Black passes
- [ ] Linting with Ruff passes
- [ ] Tests run successfully
- [ ] No import errors in any modules

## Test Results Summary

### Architecture Validation ✓
- [x] All core files exist
- [x] Project structure is complete
- [x] Python syntax is valid
- [x] All imports are properly configured
- [x] Layered architecture implemented correctly
- [x] Exception handling is in place
- [x] Logging is configured
- [x] Middlewares are setup

### Features Implemented ✓
- [x] Django REST Framework setup
- [x] Custom User model with authentication
- [x] Repository pattern for data access
- [x] Service layer for business logic
- [x] Comprehensive exception handling
- [x] Request/Response logging
- [x] Celery async task support
- [x] Docker containerization
- [x] Unfold admin theme
- [x] Code formatting with Black
- [x] Linting with Ruff

### Documentation ✓
- [x] README.md with complete setup guide
- [x] DEVELOPMENT.md with architecture details
- [x] Inline code documentation
- [x] Docker configuration files
- [x] Environment setup examples

---

For more details, refer to README.md and DEVELOPMENT.md
