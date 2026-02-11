@echo off
REM Quick setup script for Zepto Backend (Windows)

echo 🚀 Zepto Backend Setup Script
echo ==============================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+
    exit /b 1
)

echo ✓ Python found
echo.

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

echo ✓ Virtual environment created
echo.

REM Activate virtual environment
echo 🪟 Windows detected, activating venv...
call venv\Scripts\activate.bat

echo ✓ Virtual environment activated
echo.

REM Install dependencies
echo 📥 Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo ✓ Dependencies installed
echo.

REM Create .env file if it doesn't exist
if not exist .env (
    echo 📋 Creating .env file from template...
    copy .env.example .env
    echo ⚠️  Please update .env with your configuration:
    echo    - DJANGO_SECRET_KEY
    echo    - STRIPE keys
    echo    - Email configuration
)

echo.
echo 🗄️  Running migrations...
python manage.py makemigrations
python manage.py migrate

echo ✓ Migrations completed
echo.

REM Create superuser
echo 👨‍💼 Creating superuser...
echo Enter superuser details:
python manage.py createsuperuser

echo.
echo 📚 Loading sample products...
python manage.py load_products

echo.
echo ✅ Setup Complete!
echo.
echo 📖 Next steps:
echo 1. Update .env file with your Stripe and Email configuration
echo 2. Run: python manage.py runserver
echo 3. Access admin panel at: http://localhost:8000/admin
echo 4. Access API docs at: http://localhost:8000/api/
echo.
echo Happy coding! 🎉
echo.
pause
