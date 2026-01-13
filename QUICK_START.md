# Quick Start Guide

## 30 Seconds Setup

### Option 1: Docker (Recommended for Testing)

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Start all services
docker-compose -f docker-compose.dev.yml up -d

# 3. Create superuser (in a new terminal)
docker-compose -f docker-compose.dev.yml exec web python manage.py createsuperuser

# 4. Open browser
# Admin: http://localhost:8000/admin
# API: http://localhost:8000/api/users/
```

### Option 2: Local Development

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy environment
cp .env.example .env

# 4. Run migrations
python manage.py migrate

# 5. Create superuser
python manage.py createsuperuser

# 6. Start server
python manage.py runserver

# 7. Open browser
# Admin: http://localhost:8000/admin
# API: http://localhost:8000/api/users/
```

## What's Included

### ✨ Features
- **Django 4.2 LTS** - Production-ready web framework
- **REST API** - Django REST Framework with browsable API
- **Authentication** - Session and token-based auth ready
- **Logging** - Loguru with structured JSON logs
- **Exception Handling** - Custom exceptions with proper HTTP status codes
- **Admin Interface** - Modern Unfold theme
- **Task Queue** - Celery + Redis for async tasks
- **Caching** - Redis cache backend
- **Database** - PostgreSQL support (SQLite for local dev)

### 🏗️ Architecture
```
Request → View (Controller)
       ↓
    Service (Business Logic)
       ↓
   Repository (Data Access)
       ↓
   Database
```

### 📁 Project Structure
```
django-project/
├── apps/                 # Django applications
│   ├── common/          # Shared utilities
│   └── users/           # User management
│       ├── models.py    # ORM models
│       ├── views.py     # API endpoints
│       ├── services.py  # Business logic
│       ├── repositories.py  # Data access
│       └── serializers.py   # API serialization
├── core/                # Core configuration
│   ├── settings/        # Django settings
│   ├── logging/         # Loguru config
│   ├── exceptions/      # Custom exceptions
│   ├── middlewares/     # Request middlewares
│   └── utils/          # Utilities
├── tests/              # Test suite
├── requirements.txt    # Python dependencies
├── manage.py          # Django CLI
├── Dockerfile         # Production image
├── docker-compose.yml # Production orchestration
├── docker-compose.dev.yml  # Development orchestration
└── README.md          # Full documentation
```

## First Steps

### 1. Test Health Endpoint
```bash
curl http://localhost:8000/health/
# Expected response: {"status":"healthy","message":"Application is running"}
```

### 2. Register a User
```bash
curl -X POST http://localhost:8000/api/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john",
    "email": "john@example.com",
    "password": "SecurePass123",
    "password_confirm": "SecurePass123"
  }'
```

### 3. Login & Get Token
```bash
# Session auth (admin panel)
# Go to: http://localhost:8000/admin/login/

# Or use curl with basic auth
curl -u john:SecurePass123 http://localhost:8000/api/users/me/
```

### 4. View Admin Interface
- URL: http://localhost:8000/admin
- Username: (your superuser)
- Modern UI powered by Unfold theme

## Useful Commands

```bash
# Development
make dev          # Run dev server
make migrate      # Run migrations
make createsuperuser  # Create admin user
make shell        # Django shell
make format       # Format code with Black
make lint         # Lint with Ruff
make test         # Run tests

# Docker
make docker-up    # Start Docker services
make docker-down  # Stop Docker services
make docker-logs  # View Docker logs

# Or directly
docker-compose -f docker-compose.dev.yml up -d
docker-compose -f docker-compose.dev.yml logs -f web
```

## Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health/` | Health check |
| POST | `/api/users/` | Register new user |
| GET | `/api/users/` | List users (auth required) |
| GET | `/api/users/{id}/` | Get user details |
| PATCH | `/api/users/{id}/` | Update user |
| DELETE | `/api/users/{id}/` | Delete user |
| GET | `/api/users/me/` | Current user profile |
| POST | `/api/users/{id}/verify/` | Verify user |
| GET | `/admin/` | Django admin panel |

## Logging

### View Logs
```bash
# Application logs
tail -f logs/app_*.log

# Error logs
tail -f logs/errors_*.log

# Structured JSON (for parsing)
tail -f logs/structured_*.jsonl
```

### Example Log Entries
```json
{
  "time": "2024-01-15 10:30:45.123",
  "level": "INFO",
  "logger": "apps.users.services",
  "function": "register_user",
  "line": 42,
  "message": "User registered successfully: john@example.com"
}
```

## Configuration

### Environment Variables

**Development (already in .env.example):**
```env
DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production
ALLOWED_HOSTS=localhost,127.0.0.1
DB_ENGINE=django.db.backends.sqlite3
LOG_LEVEL=DEBUG
```

**Production:**
```env
DEBUG=False
SECRET_KEY=generate-with: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_ENGINE=django.db.backends.postgresql
DB_HOST=postgres-db-host
LOG_LEVEL=INFO
```

## Troubleshooting

### Port 8000 in use?
```bash
lsof -i :8000
kill -9 <PID>
```

### Database error?
```bash
# Reset database (local dev only)
rm db.sqlite3
python manage.py migrate
```

### Docker issues?
```bash
# Rebuild without cache
docker-compose -f docker-compose.dev.yml build --no-cache

# Clean up everything
docker system prune -a
```

## Next Steps

1. **Read Documentation**
   - [README.md](README.md) - Complete setup & features
   - [DEVELOPMENT.md](DEVELOPMENT.md) - Architecture & development guide
   - [TESTING.md](TESTING.md) - Testing guide

2. **Understand Architecture**
   - Layered architecture pattern
   - Repository pattern for data access
   - Service layer for business logic
   - Custom exception handling

3. **Add Your Features**
   - Copy apps/users/ structure
   - Create models in models.py
   - Create repository methods
   - Create service methods
   - Create views/endpoints
   - Add tests

4. **Deploy**
   - Use production docker-compose.yml
   - Configure .env with production values
   - Set up PostgreSQL & Redis
   - Configure HTTPS & domain
   - Set up backups

## Support & Resources

- Django Docs: https://docs.djangoproject.com/
- DRF Docs: https://www.django-rest-framework.org/
- Loguru Docs: https://loguru.readthedocs.io/
- Docker Docs: https://docs.docker.com/

## Project Features Checklist

- [x] Modern Django 4.2 LTS
- [x] REST API with DRF
- [x] Custom User model
- [x] Layered architecture
- [x] Centralized logging
- [x] Exception handling
- [x] Repository pattern
- [x] Service layer
- [x] Celery async tasks
- [x] Redis caching
- [x] PostgreSQL support
- [x] Docker containerization
- [x] Modern admin interface
- [x] Code formatting (Black)
- [x] Code linting (Ruff)
- [x] Pre-commit hooks
- [x] Comprehensive tests
- [x] Full documentation

---

**Built with enterprise-grade practices** ⚡
