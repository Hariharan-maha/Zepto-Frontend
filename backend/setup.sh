#!/bin/bash
# Quick setup script for Zepto Backend

echo "🚀 Zepto Backend Setup Script"
echo "=============================="
echo ""

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.8+"
    exit 1
fi

echo "✓ Python found"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "✓ Virtual environment created"
echo ""

# Activate based on OS
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    echo "🪟 Windows detected, activating venv..."
    source venv/Scripts/activate
else
    echo "🐧 Unix/Linux/Mac detected, activating venv..."
    source venv/bin/activate
fi

echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "✓ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📋 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration:"
    echo "   - DJANGO_SECRET_KEY"
    echo "   - STRIPE keys"
    echo "   - Email configuration"
fi

echo ""
echo "🗄️  Running migrations..."
python manage.py makemigrations
python manage.py migrate

echo "✓ Migrations completed"
echo ""

# Create superuser if database is fresh
echo "👨‍💼 Creating superuser..."
echo "Enter superuser details:"
python manage.py createsuperuser

echo ""
echo "📚 Loading sample products..."
python manage.py load_products

echo ""
echo "✅ Setup Complete!"
echo ""
echo "📖 Next steps:"
echo "1. Update .env file with your Stripe and Email configuration"
echo "2. Run: python manage.py runserver"
echo "3. Access admin panel at: http://localhost:8000/admin"
echo "4. Access API docs at: http://localhost:8000/api/"
echo ""
echo "Happy coding! 🎉"
