#!/bin/bash
# Initialize Django project for local development

set -e

echo "🚀 Initializing Django Project..."

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "✅ Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

# Copy .env if not exists
if [ ! -f ".env" ]; then
    echo "🔧 Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration"
fi

# Run migrations
echo "🔄 Running database migrations..."
python manage.py migrate

# Create superuser if no users exist
echo "👤 Creating superuser (press Ctrl+C to skip)..."
python manage.py createsuperuser || true

# Collect static files
echo "📂 Collecting static files..."
python manage.py collectstatic --noinput --clear || true

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p logs media staticfiles

echo ""
echo "✨ Project initialized successfully!"
echo ""
echo "Next steps:"
echo "1. Update .env with your configuration"
echo "2. Run 'make dev' to start the development server"
echo "3. Access admin at http://localhost:8000/admin"
echo ""
