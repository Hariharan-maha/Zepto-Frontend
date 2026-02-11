# Zepto Backend API Testing Guide

This guide provides comprehensive examples for testing all endpoints using `curl` or Postman.

## Base URL
```
http://localhost:8000/api
```

## Authentication

All protected endpoints require the `Authorization` header with a Bearer token:
```
Authorization: Bearer {access_token}
```

---

## 1. Authentication Endpoints

### Register User

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john",
    "email": "john@example.com",
    "password": "securepass123",
    "password2": "securepass123",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "username": "john",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe"
  },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Login

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john",
    "password": "securepass123"
  }'
```

### Refresh Token

```bash
curl -X POST http://localhost:8000/api/auth/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }'
```

### Get Profile

```bash
curl -X GET http://localhost:8000/api/auth/profile/ \
  -H "Authorization: Bearer {access_token}"
```

### Update Profile

```bash
curl -X PUT http://localhost:8000/api/auth/profile/update/ \
  -H "Authorization: Bearer {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+1234567890",
    "address": "123 Main St",
    "city": "New York",
    "state": "NY",
    "zip_code": "10001",
    "country": "USA"
  }'
```

---

## 2. Product Endpoints

### List All Products

```bash
curl -X GET http://localhost:8000/api/products/
```

### List Products by Category

```bash
curl -X GET http://localhost:8000/api/products/?category=Electronics
```

### Search Products

```bash
curl -X GET "http://localhost:8000/api/products/?search=laptop"
```

### Get Product Details

```bash
curl -X GET http://localhost:8000/api/products/1/
```

### Get Product Reviews

```bash
curl -X GET http://localhost:8000/api/products/1/reviews/
```

### Add Product Review

```bash
curl -X POST http://localhost:8000/api/products/1/reviews/add/ \
  -H "Authorization: Bearer {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 5,
    "title": "Excellent product!",
    "comment": "Great quality and fast delivery. Highly recommended!"
  }'
```

---

## 3. Shopping Cart Endpoints

### Get Cart

```bash
curl -X GET http://localhost:8000/api/cart/ \
  -H "Authorization: Bearer {access_token}"
```

### Add Item to Cart

```bash
curl -X POST http://localhost:8000/api/cart/ \
  -H "Authorization: Bearer {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2
  }'
```

### Update Cart Item Quantity

```bash
curl -X PUT http://localhost:8000/api/cart/items/1/ \
  -H "Authorization: Bearer {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "quantity": 5
  }'
```

### Remove Item from Cart

```bash
curl -X DELETE http://localhost:8000/api/cart/items/1/ \
  -H "Authorization: Bearer {access_token}"
```

### Clear Entire Cart

```bash
curl -X POST http://localhost:8000/api/cart/clear/ \
  -H "Authorization: Bearer {access_token}"
```

---

## 4. Order Endpoints

### Create Checkout Session

```bash
curl -X POST http://localhost:8000/api/orders/create-checkout-session/ \
  -H "Content-Type: application/json" \
  -d '{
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
  }'
```

**Response:**
```json
{
  "sessionId": "cs_test_xxx",
  "url": "https://checkout.stripe.com/pay/...",
  "order_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Verify Payment After Checkout

After user completes Stripe checkout, verify with:

```bash
curl -X POST http://localhost:8000/api/orders/verify-payment/ \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "cs_test_xxx",
    "order_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

### Get Authenticated User's Orders

```bash
curl -X GET http://localhost:8000/api/orders/ \
  -H "Authorization: Bearer {access_token}"
```

### Get Order Details (by Order ID)

```bash
curl -X GET http://localhost:8000/api/orders/550e8400-e29b-41d4-a716-446655440000/
```

---

## 5. Admin Endpoints

All admin endpoints require a user with `is_staff=True` permission.

### Get All Orders (Admin)

```bash
curl -X GET http://localhost:8000/api/admin/orders/ \
  -H "Authorization: Bearer {admin_access_token}"
```

### Update Order Status (Admin)

```bash
curl -X PUT http://localhost:8000/api/admin/orders/550e8400-e29b-41d4-a716-446655440000/update-status/ \
  -H "Authorization: Bearer {admin_access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "shipped",
    "notes": "Order has been shipped via FedEx"
  }'
```

Valid statuses:
- `pending` - Order created, payment awaiting
- `processing` - Payment received, processing order
- `paid` - Payment confirmed
- `shipped` - Order dispatched
- `delivered` - Order delivered to customer
- `cancelled` - Order cancelled
- `failed` - Payment failed

### Create Product (Admin)

```bash
curl -X POST http://localhost:8000/api/admin/products/create/ \
  -H "Authorization: Bearer {admin_access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "iPhone 15",
    "description": "Latest Apple smartphone",
    "price_cents": 99999,
    "image": "https://example.com/iphone15.jpg",
    "count_in_stock": 50,
    "category": "Electronics",
    "rating": 0
  }'
```

### Bulk Create Products (Admin)

```bash
curl -X POST http://localhost:8000/api/admin/products/bulk-create/ \
  -H "Authorization: Bearer {admin_access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "products": [
      {
        "name": "Product 1",
        "price_cents": 1000,
        "count_in_stock": 10,
        "category": "Electronics",
        "description": "Description here"
      },
      {
        "name": "Product 2",
        "price_cents": 2000,
        "count_in_stock": 20,
        "category": "Electronics",
        "description": "Description here"
      }
    ]
  }'
```

---

## Response Status Codes

- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Missing or invalid authentication
- `403 Forbidden` - Access denied (e.g., admin-only endpoint)
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

## Error Responses

Error responses have the format:

```json
{
  "error": "Error message here"
}
```

or

```json
{
  "field_name": [
    "Error message for this field"
  ]
}
```

---

## Testing with Postman

1. Create a new Postman collection
2. Set base URL: `http://localhost:8000/api`
3. Create requests for each endpoint
4. In the Authorization tab, select "Bearer Token"
5. Add the token you received from login response

### Environment Variables (in Postman)

```
{
  "baseUrl": "http://localhost:8000/api",
  "accessToken": "{{access_token}}",
  "refreshToken": "{{refresh_token}}"
}
```

---

## Common Issues & Solutions

### 401 Unauthorized
- Check if token is being sent in Authorization header
- Token might have expired, use refresh endpoint
- Token must be in format: `Bearer {token}`

### 403 Forbidden
- User is not staff/admin for admin endpoints
- Check user permissions in Django admin

### 404 Not Found
- Invalid product/order ID
- Check if resource exists in database

### 400 Bad Request
- Check request body format (valid JSON)
- All required fields must be included
- Verify field data types match API spec

### CORS Error (Frontend)
- Check `CORS_ALLOWED_ORIGINS` in Django settings
- Add frontend URL to allowed origins if needed

---

## Debug Mode

To test in Django shell:

```bash
python manage.py shell
```

Then:

```python
from django.contrib.auth.models import User
from api.models import Product, Order

# Get user
user = User.objects.get(username='john')

# Get products
products = Product.objects.all()

# Get orders
orders = Order.objects.filter(user=user)
```

---

## Next Steps

1. Test authentication flow first
2. Create products
3. Test cart functionality
4. Create mock orders
5. Test payment flow with Stripe test keys
6. Test admin endpoints with staff user

For more details, see `BACKEND_README.md`
