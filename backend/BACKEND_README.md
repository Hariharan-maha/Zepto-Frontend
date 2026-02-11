# Zepto Backend API

A comprehensive Django REST Framework backend for the Zepto e-commerce platform with full authentication, product management, shopping cart, orders, payments, and email notifications.

## Features

### 🔐 Authentication
- User registration and login with JWT tokens
- User profile management
- Secure password handling

### 📦 Products
- Product listing and details
- Product categories
- Product ratings
- Customer reviews

### 🛒 Shopping Cart
- Add/remove items from cart
- Update quantities
- Cart persistence for authenticated users

### 💳 Orders & Payments
- Order creation and management
- Stripe payment integration
- Payment verification
- Order tracking
- Order status updates

### 📧 Email Notifications
- Order confirmation emails
- Shipping notification emails
- Delivery confirmation emails

### 👨‍💼 Admin Dashboard
- Full admin interface for managing products, orders, users
- Order status management
- Bulk product import

## Tech Stack

- **Django 4.2+**
- **Django REST Framework**
- **JWT Authentication** (djangorestframework-simplejwt)
- **Stripe Payment** integration
- **SQLite** (development) or PostgreSQL (production)
- **CORS** enabled for frontend integration

## Installation

### 1. Prerequisites
- Python 3.8+
- pip
- virtualenv (recommended)

### 2. Setup Virtual Environment

```bash
cd backend
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create Environment File

Create a `.env` file in the `backend/` directory:

```
DEBUG=1
DJANGO_SECRET_KEY=your-secret-key-here
STRIPE_SECRET_KEY=sk_test_your_stripe_key
STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_key
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
FRONTEND_URL=http://localhost:5173
```

### 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Admin User

```bash
python manage.py createsuperuser
```

### 7. Load Sample Data (Optional)

```bash
python manage.py shell
```

Then run:
```python
from api.models import Product

products = [
    Product.objects.create(
        name="Laptop",
        description="High-performance laptop",
        price_cents=99999,
        image="https://via.placeholder.com/300",
        count_in_stock=10,
        category="Electronics",
        rating=4.5
    ),
    # Add more products...
]
```

### 8. Start Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/`

## API Documentation

### Authentication Endpoints

#### Register User
```
POST /api/auth/register/
Content-Type: application/json

{
  "username": "john",
  "email": "john@example.com",
  "password": "secure_password",
  "password2": "secure_password",
  "first_name": "John",
  "last_name": "Doe"
}
```

#### Login
```
POST /api/auth/login/
Content-Type: application/json

{
  "username": "john",
  "password": "secure_password"
}

Response:
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### Get Profile
```
GET /api/auth/profile/
Authorization: Bearer {access_token}
```

#### Update Profile
```
PUT /api/auth/profile/update/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "phone": "+1234567890",
  "address": "123 Main St",
  "city": "New York",
  "state": "NY",
  "zip_code": "10001",
  "country": "USA"
}
```

### Product Endpoints

#### List Products
```
GET /api/products/
GET /api/products/?category=Electronics
GET /api/products/?search=laptop
```

#### Get Product Details
```
GET /api/products/{id}/
```

#### Get Product Reviews
```
GET /api/products/{id}/reviews/
```

#### Add Product Review
```
POST /api/products/{id}/reviews/add/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "rating": 5,
  "title": "Great product!",
  "comment": "Amazing quality and fast delivery"
}
```

### Cart Endpoints

#### Get Cart
```
GET /api/cart/
Authorization: Bearer {access_token}
```

#### Add to Cart
```
POST /api/cart/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "product_id": 1,
  "quantity": 2
}
```

#### Update Cart Item
```
PUT /api/cart/items/{item_id}/
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "quantity": 3
}
```

#### Remove from Cart
```
DELETE /api/cart/items/{item_id}/
Authorization: Bearer {access_token}
```

#### Clear Cart
```
POST /api/cart/clear/
Authorization: Bearer {access_token}
```

### Order Endpoints

#### Create Checkout Session
```
POST /api/orders/create-checkout-session/
Content-Type: application/json

{
  "items": [
    {"product": 1, "quantity": 2},
    {"product": 2, "quantity": 1}
  ],
  "email": "customer@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890",
  "address": "123 Main St",
  "city": "New York",
  "state": "NY",
  "zip_code": "10001",
  "country": "USA"
}

Response:
{
  "sessionId": "cs_test_xxx",
  "url": "https://checkout.stripe.com/pay/...",
  "order_id": "uuid-xxx"
}
```

#### Verify Payment
```
POST /api/orders/verify-payment/
Content-Type: application/json

{
  "session_id": "cs_test_xxx",
  "order_id": "uuid-xxx"
}
```

#### Get Orders (Authenticated)
```
GET /api/orders/
Authorization: Bearer {access_token}
```

#### Get Order Details
```
GET /api/orders/{order_id}/
```

### Admin Endpoints

#### Get All Orders
```
GET /api/admin/orders/
Authorization: Bearer {admin_access_token}
```

#### Update Order Status
```
PUT /api/admin/orders/{order_id}/update-status/
Authorization: Bearer {admin_access_token}
Content-Type: application/json

{
  "status": "shipped",
  "notes": "Order has been shipped"
}
```

Status options: `pending`, `processing`, `paid`, `shipped`, `delivered`, `cancelled`, `failed`

#### Create Product
```
POST /api/admin/products/create/
Authorization: Bearer {admin_access_token}
Content-Type: application/json

{
  "name": "iPhone 15",
  "description": "Latest Apple iPhone",
  "price_cents": 99999,
  "image": "https://example.com/image.jpg",
  "count_in_stock": 50,
  "category": "Electronics",
  "rating": 0
}
```

#### Bulk Create Products
```
POST /api/admin/products/bulk-create/
Authorization: Bearer {admin_access_token}
Content-Type: application/json

{
  "products": [
    {
      "name": "Product 1",
      "price_cents": 1000,
      "count_in_stock": 10,
      ...
    },
    ...
  ]
}
```

## Stripe Webhook Setup

To receive payment notifications from Stripe:

1. Go to Stripe Dashboard > Developers > Webhooks
2. Add endpoint: `https://yourdomain.com/api/webhook/`
3. Select events: `checkout.session.completed`
4. Copy webhook signing secret to `STRIPE_WEBHOOK_SECRET` environment variable

## Email Configuration

### Gmail Setup (Recommended for development)

1. Enable 2-Factor Authentication on your Google Account
2. Generate an App Password at https://myaccount.google.com/apppasswords
3. Use the app password in `EMAIL_HOST_PASSWORD`

```
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

### Console Email (Development)

For development without email setup:

```
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

## Database

### SQLite (Development)
- Already configured in settings
- Database file: `backend/db.sqlite3`

### PostgreSQL (Production)

1. Install PostgreSQL package:
```
pip install psycopg2-binary
```

2. Update settings.py:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'zepto_db',
        'USER': 'postgres',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## Running Tests

```bash
python manage.py test
```

## Deployment

### Using Gunicorn

1. Install Gunicorn:
```
pip install gunicorn
```

2. Run server:
```
gunicorn zepto_backend.wsgi:application --bind 0.0.0.0:8000
```

### Using Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "zepto_backend.wsgi:application", "--bind", "0.0.0.0:8000"]
```

Build and run:
```bash
docker build -t zepto-backend .
docker run -p 8000:8000 zepto-backend
```

## Model Structure

### User Models
- **User**: Django built-in user model
- **UserProfile**: Extended user information

### Product Models
- **Product**: Product details and inventory
- **Category**: Product categories
- **Review**: Customer reviews and ratings

### Order Models
- **Order**: Main order information
- **OrderItem**: Individual items in an order
- **OrderTracking**: Shipment tracking information

### Cart Models
- **Cart**: User's shopping cart
- **CartItem**: Items in the cart

## Troubleshooting

### Migration errors
```bash
python manage.py makemigrations --empty api --name fix_issue
```

### Database locked
```bash
rm backend/db.sqlite3
python manage.py migrate
```

### CORS issues
- Check `CORS_ALLOWED_ORIGINS` in settings.py
- Update with your frontend URL

### Email not sending
- Check email credentials in .env
- Verify Gmail app password (if using Gmail)
- Check email console output (if using console backend)

## Support & Contributing

For issues or contributions, please contact the development team.

## License

This project is proprietary software for Zepto.
