# Enterprise Django Project Template

A production-ready Django project template with modern best practices, including centralized logging with loguru, comprehensive exception handling, modern admin interface with Unfold, and containerized deployment with Docker.

## Features

- **Django 5.0** with Django REST Framework
- **Loguru Integration** - Centralized, structured logging with file rotation and JSON output
- **Comprehensive Exception Handling** - Custom exception hierarchy with detailed logging
- **Unfold Admin Theme** - Modern, feature-rich Django admin interface
- **Docker & Docker Compose** - Multi-container setup with PostgreSQL, Redis, Celery
- **Code Quality** - Ruff linter and Black formatter pre-configured
- **Security Best Practices** - CSRF protection, CORS configuration, secure headers
- **Structured Project Layout** - Clean separation of concerns and scalable architecture

## Prerequisites

- Python 3.11+
- Docker and Docker Compose
- PostgreSQL 16+ (for production)
- Redis 7+ (for caching and Celery)

## Quick Start

### Local Development Setup

1. **Clone and setup environment:**
```bash
cd django-project
cp .env.example .env
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Initialize database:**
```bash
python manage.py migrate
python manage.py createsuperuser
```

3. **Run development server:**
```bash
python manage.py runserver
```

Access the admin panel at `http://localhost:8000/admin/`

### Docker Setup (Production-Ready)

1. **Build and start services:**
```bash
cp .env.example .env
docker-compose up -d
```

2. **Create superuser:**
```bash
docker-compose exec web python manage.py createsuperuser
```

3. **Access the application:**
- Web App: `http://localhost:8000`
- Admin Panel: `http://localhost:8000/admin`
- API: `http://localhost:8000/api/`

## Project Structure

```
django-project/
├── core/                           # Project core configuration
│   ├── settings/
│   │   ├── base.py                # Main Django settings
│   │   └── __init__.py
│   ├── logging/                    # Loguru configuration
│   │   ├── logger.py              # Logger setup
│   │   └── __init__.py
│   ├── exceptions/                 # Custom exceptions
│   │   ├── handlers.py            # Exception definitions
│   │   └── __init__.py
│   ├── middlewares/               # Django middlewares
│   │   ├── exception.py           # Exception handling middleware
│   │   ├── logging.py             # Request logging middleware
│   │   └── __init__.py
│   ├── utils/                     # Utility functions
│   │   ├── exceptions.py          # DRF exception handler
│   │   └── __init__.py
│   ├── urls.py                    # URL routing
│   ├── wsgi.py                    # WSGI application
│   └── __init__.py
├── apps/                          # Django applications
│   ├── common/                    # Common utilities and base models
│   │   ├── models.py             # TimeStampedModel base class
│   │   ├── views.py              # Common views (health check)
│   │   └── apps.py
│   └── users/                     # User management app
│       ├── models.py             # Custom User model
│       ├── admin.py              # Admin configuration
│       ├── views.py              # User views
│       └── apps.py
├── static/                        # Static files (CSS, JS, images)
├── media/                         # User uploaded files
├── logs/                          # Application logs
├── templates/                     # HTML templates
├── docker/                        # Docker-related files
├── scripts/                       # Utility scripts
├── manage.py                      # Django management script
├── Dockerfile                     # Docker image definition
├── docker-compose.yml             # Multi-container setup
├── pyproject.toml                 # Ruff and Black configuration
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variables template
├── .gitignore                     # Git ignore rules
├── .dockerignore                  # Docker ignore rules
└── README.md                      # This file
```

## Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```env
DEBUG=False
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_ENGINE=django.db.backends.postgresql
DB_NAME=django_db
DB_USER=django_user
DB_PASSWORD=your_password
DB_HOST=postgres
DB_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0

# Logging
LOG_LEVEL=INFO
LOG_DIR=logs
```

## Logging

The project uses loguru for comprehensive logging:

### Log Files

- `logs/app_{date}.log` - General application logs
- `logs/errors_{date}.log` - Error logs only
- `logs/structured_{date}.jsonl` - Structured JSON logs for ELK/monitoring

### Usage

```python
from core.logging import logger

# Log at different levels
logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical message")

# With extra context
logger.info("User logged in", extra={"user_id": 123, "ip": "192.168.1.1"})

# Exception logging
try:
    result = 10 / 0
except ZeroDivisionError:
    logger.exception("Division by zero occurred")
```

## Exception Handling

Custom exceptions for consistent API responses:

```python
from core.exceptions import (
    BadRequestException,
    NotFoundException,
    ValidationException,
    AuthenticationException,
    AuthorizationException,
)

# Usage in views
if not user_data.get('email'):
    raise ValidationException(
        message="Email is required",
        details={"field": "email"}
    )

if not user:
    raise NotFoundException(
        message="User not found",
        details={"user_id": user_id}
    )
```

## Code Quality

### Format Code with Black

```bash
# Format all files
black .

# Format specific file
black apps/users/models.py
```

### Lint Code with Ruff

```bash
# Check for issues
ruff check .

# Fix auto-fixable issues
ruff check . --fix

# Check with specific rules
ruff check . --select E,W,F
```

## Database Migrations

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Check migration status
python manage.py showmigrations
```

## API Documentation

The project uses Django REST Framework. Visit `/api/` for browsable API.

### Health Check

```bash
curl http://localhost:8000/health/
```

## Admin Interface

Access at `/admin/` with Unfold theme features:
- Modern, responsive design
- Customizable sidebar navigation
- Advanced filtering and search
- Inline editing for related objects

## Celery Tasks

Background task processing with Celery and Redis:

```python
# Define task in apps/yourapp/tasks.py
from celery import shared_task
from core.logging import logger

@shared_task
def process_data(data_id):
    logger.info(f"Processing data {data_id}")
    # Your task logic here
    return {"status": "completed"}
```

Execute via docker-compose services: `celery` worker and `celery-beat` scheduler.

## Deployment

### Using Docker Compose

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f web

# Stop services
docker-compose down

# Remove all data
docker-compose down -v
```

### Production Checklist

- [ ] Set `DEBUG=False`
- [ ] Generate a new `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS` with your domain
- [ ] Use PostgreSQL instead of SQLite
- [ ] Set strong database passwords
- [ ] Configure email backend for notifications
- [ ] Enable HTTPS and CSRF protection
- [ ] Set up proper log rotation
- [ ] Configure backup strategy for database
- [ ] Use environment-specific settings

## Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.users

# Run with coverage
coverage run --source='apps' manage.py test
coverage report
coverage html
```

## Monitoring

The application exposes health check endpoint:

```bash
curl http://localhost:8000/health/
```

Structured JSON logs are available in `logs/structured_*.jsonl` for integration with ELK stack or similar monitoring solutions.

## Common Commands

```bash
# Create superuser
python manage.py createsuperuser

# Shell with Django context
python manage.py shell

# Database shell
python manage.py dbshell

# Show all installed apps
python manage.py startapp myapp

# Check for security issues
python manage.py check --deploy
```

## Troubleshooting

### Database connection errors
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres
```

### Redis connection errors
```bash
# Check if Redis is running
docker-compose ps redis

# Test Redis connection
docker-compose exec redis redis-cli ping
```

### Permission denied errors
```bash
# Fix file permissions
docker-compose exec web chown -R appuser:appuser /app
```

## Contributing

1. Follow PEP 8 style guide (enforced by Black and Ruff)
2. Add tests for new features
3. Update documentation
4. Create descriptive commit messages

## Performance Optimization

- Static files are served via WhiteNoise
- Database queries are optimized with select_related/prefetch_related
- Caching is configured with Redis
- Celery handles long-running tasks asynchronously

## Security

- CSRF protection enabled
- CORS configured for specific origins
- Secure headers (X-Frame-Options, CSP, etc.)
- SQL injection protection via ORM
- XSS protection with template escaping
- Rate limiting on API endpoints

## License

MIT License

## Support

For issues and questions:
- Check documentation in relevant modules
- Review Django and DRF official documentation
- Check logs in `logs/` directory for detailed error information

---

Built with ❤️ following enterprise-grade practices
