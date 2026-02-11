# Zepto Backend (Django)

Minimal Django backend with Django REST Framework and Stripe Checkout integration.

Quick start

1. Create a virtualenv and install requirements:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Set environment variables (example):

Windows PowerShell:

```powershell
$env:DJANGO_DEBUG='1'
$env:STRIPE_SECRET_KEY='sk_test_...'
$env:STRIPE_WEBHOOK_SECRET='whsec_...'
```

3. Run migrations and start server:

```bash
python manage.py migrate
python manage.py runserver 8000
```

API endpoints

- `GET /api/products/` - list products
- `GET /api/products/<id>/` - product detail
- `POST /api/create-checkout-session/` - create Stripe Checkout Session. Body: JSON {"items": [{"product": 1, "quantity": 2}], "email": "buyer@example.com"}
- `POST /api/webhook/` - Stripe webhook endpoint (configure in Stripe dashboard)

Connect frontend

Set `STRIPE_PUBLISHABLE_KEY` in the frontend and call the `create-checkout-session` endpoint to obtain a session URL or ID. Use `success_url` and `cancel_url` in the request body to point to your frontend routes.
