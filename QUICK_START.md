# 🚀 Zepto Backend - Quick Start Guide

## Overview

This is a fully-featured Django REST Framework backend for the Zepto e-commerce platform with:

✅ JWT Authentication  
✅ Product Management  
✅ Shopping Cart  
✅ Orders & Payment Processing (Stripe)  
✅ Email Notifications  
✅ Admin Dashboard  
✅ Product Reviews & Ratings  

## Prerequisites

- Python 3.8+
- pip
- Stripe account (for payments)
- Email account (Gmail recommended)

## One-Command Setup (Windows)

```bash
cd backend
setup.bat
```

## One-Command Setup (macOS/Linux)

```bash
cd backend
chmod +x setup.sh
./setup.sh
```

## Manual Setup

### 1. Create Virtual Environment

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add:
# - DJANGO_SECRET_KEY (any random string)
# - STRIPE keys (from Stripe dashboard)
# - Email credentials (Gmail)
```

### 4. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Admin User

```bash
python manage.py createsuperuser
```

### 6. Load Sample Products

```bash
python manage.py load_products
```

### 7. Start Server

```bash
python manage.py runserver
```

Server will be running at: **http://localhost:8000**

---

## Key URLs

| URL | Purpose |
|-----|---------|
| http://localhost:8000/admin | Admin Dashboard |
| http://localhost:8000/api | API Root |
| http://localhost:8000/api/products | Product List |
| http://localhost:8000/api/cart | Shopping Cart |
| http://localhost:8000/api/orders | Orders |

---

## Frontend Integration

### API Base URL

```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

### Authentication Flow

```javascript
// 1. Register
POST /auth/register/
{
  username, email, password, password2, first_name, last_name
}

// 2. Login
POST /auth/login/
{
  username, password
}
// Response: { access, refresh, user }

// 3. Use access token for all requests
Authorization: Bearer {access_token}

// 4. Refresh token when expired
POST /auth/refresh/
{
  refresh: {refresh_token}
}
```

### Essential Endpoints

#### Products
```
GET /products/ - List all products
GET /products/?category=Electronics - Filter by category
GET /products/1/ - Get product details
POST /products/1/reviews/add/ - Add review
GET /products/1/reviews/ - Get reviews
```

#### Cart (Authenticated)
```
GET /cart/ - Get user's cart
POST /cart/ - Add item
PUT /cart/items/1/ - Update item quantity
DELETE /cart/items/1/ - Remove item
POST /cart/clear/ - Clear cart
```

#### Orders
```
POST /orders/create-checkout-session/ - Create Stripe session
POST /orders/verify-payment/ - Verify payment
GET /orders/ - Get user's orders
GET /orders/{order_id}/ - Get order details
```

---

## Environment Variables

```bash
# Django
DEBUG=1
DJANGO_SECRET_KEY=your-secret-key

# Stripe
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx

# Email (Gmail)
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Frontend
FRONTEND_URL=http://localhost:5173
```

---

## Admin Panel Features

1. **Products** - Create, edit, delete products
2. **Orders** - View all orders, update status
3. **Users** - Manage users and permissions
4. **Reviews** - Moderate customer reviews
5. **Order Tracking** - Manage shipping info

---

## Testing Endpoints with curl

### Register User

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "securepass123",
    "password2": "securepass123",
    "first_name": "Test",
    "last_name": "User"
  }'
```

### Get Token

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "securepass123"
  }'
```

### Get Products

```bash
curl http://localhost:8000/api/products/
```

See **API_TESTING_GUIDE.md** for comprehensive testing examples.

---

## Stripe Setup

### 1. Get Stripe Keys

- Go to https://dashboard.stripe.com
- Get your Secret Key and Publishable Key
- Add to `.env` file

### 2. Webhook Setup

- In Stripe Dashboard → Developers → Webhooks
- Add endpoint: `http://yourdomain.com/api/webhook/`
- Select: `checkout.session.completed`
- Copy webhook secret to `.env`

### 3. Test Payments

Use Stripe test card: `4242 4242 4242 4242`

---

## Email Configuration

### Gmail Setup

1. Enable 2-Factor Authentication on Google Account
2. Create App Password at https://myaccount.google.com/apppasswords
3. Use app password in `.env`:

```env
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Development (Console Email)

In `.env`:
```env
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

Emails will print to console instead of sending.

---

## Database

### SQLite (Default for Development)

- No additional setup needed
- Database: `backend/db.sqlite3`
- Good for development and testing

### PostgreSQL (For Production)

1. Install: `pip install psycopg2-binary`
2. Update `DATABASES` in `settings.py`
3. Create database and run migrations

---

## Troubleshooting

### Migrations Error

```bash
python manage.py makemigrations
python manage.py migrate
```

### Database Reset

```bash
rm backend/db.sqlite3
python manage.py migrate
python manage.py createsuperuser
python manage.py load_products
```

### CORS Error

Update `CORS_ALLOWED_ORIGINS` in `settings.py` with your frontend URL.

### Port Already in Use

```bash
# Linux/Mac
lsof -ti:8000 | xargs kill -9

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

---

## Project Structure

```
backend/
├── zepto_backend/          # Main Django project
│   ├── settings.py        # Configuration
│   ├── urls.py           # URL routing
│   └── wsgi.py           # WSGI config
├── api/                    # Main app
│   ├── models.py         # Database models
│   ├── views.py          # API endpoints
│   ├── serializers.py    # Data validation
│   ├── urls.py           # API routes
│   ├── admin.py          # Admin interface
│   ├── signals.py        # Auto model creation
│   └── management/       # Management commands
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
└── manage.py             # Django CLI
```

---

## Models Overview

### User Models
- `User` - Django built-in user
- `UserProfile` - Extended user info (phone, address, etc)

### Product Models
- `Product` - Product details
- `Review` - Customer reviews

### Order Models
- `Order` - Main order info
- `OrderItem` - Items in order
- `OrderTracking` - Shipping info

### Cart Models
- `Cart` - User's shopping cart
- `CartItem` - Items in cart

---

## API Documentation

Comprehensive API documentation: **API_TESTING_GUIDE.md**

Full backend documentation: **BACKEND_README.md**

---

## Common Tasks

### Add a New Product

Admin Dashboard → Products → Add Product

Or via API:
```bash
curl -X POST http://localhost:8000/api/admin/products/create/ \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Product Name",
    "price_cents": 9999,
    "count_in_stock": 50,
    "category": "Electronics",
    "description": "Product description"
  }'
```

### Update Order Status

Admin Dashboard → Orders → Select Order → Change Status

Or via API:
```bash
curl -X PUT http://localhost:8000/api/admin/orders/{order_id}/update-status/ \
  -H "Authorization: Bearer {admin_token}" \
  -H "Content-Type: application/json" \
  -d '{"status": "shipped"}'
```

### View All Orders

Admin Dashboard → Orders

Or via API:
```bash
curl http://localhost:8000/api/admin/orders/ \
  -H "Authorization: Bearer {admin_token}"
```

---

## Deployment

### Using Gunicorn

```bash
pip install gunicorn
gunicorn zepto_backend.wsgi:application --bind 0.0.0.0:8000
```

### Using Docker

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "zepto_backend.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### Environment for Production

- Set `DEBUG=0`
- Use strong `DJANGO_SECRET_KEY`
- Use PostgreSQL instead of SQLite
- Enable HTTPS
- Set up proper CORS origins
- Configure real email backend

---

## Support & Help

For API questions, see: **API_TESTING_GUIDE.md**

For setup issues, check: **BACKEND_README.md**

For code details, review the comments in source files.

---

## Next Steps

1. ✅ Setup backend
2. ✅ Test endpoints with curl or Postman
3. ✅ Setup frontend integration
4. ✅ Configure Stripe for payments
5. ✅ Setup email notifications
6. ✅ Deploy to production

---

Happy coding! 🎉
