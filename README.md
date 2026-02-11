# 🛍️ Zepto - E-commerce Platform

A complete full-stack e-commerce platform with modern frontend and production-ready backend.

## 📋 Project Structure

```
zepto/
├── zepto-frontend/          # React/Vite frontend
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── context/         # Context providers
│   │   ├── api/             # API integration (ADD)
│   │   └── App.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
│
├── backend/                 # Django REST backend
│   ├── zepto_backend/       # Main Django project
│   ├── api/                 # Main app
│   │   ├── models.py        # Database models
│   │   ├── views.py         # API endpoints
│   │   ├── serializers.py   # Data validation
│   │   ├── urls.py          # API routes
│   │   └── admin.py         # Admin interface
│   ├── requirements.txt
│   ├── .env.example
│   ├── manage.py
│   ├── setup.sh / setup.bat
│   └── db.sqlite3
│
├── 📖 BACKEND_IMPLEMENTATION_SUMMARY.md
├── 📖 QUICK_START.md
├── 📖 BACKEND_INTEGRATION.md (Backend docs)
├── 📖 FRONTEND_INTEGRATION.md (React integration guide)
└── 📖 This file
```

## 🚀 Getting Started

### Option 1: Quick Start (Recommended)

Follow the **QUICK_START.md** guide in this directory.

### Option 2: Backend First

```bash
# Windows
cd backend
setup.bat

# Unix/Linux/Mac
cd backend
chmod +x setup.sh
./setup.sh
```

### Option 3: Frontend Only (Development)

```bash
cd zepto-frontend
npm install
npm run dev
```

---

## 📚 Documentation

### For Backend Setup
👉 **[QUICK_START.md](./QUICK_START.md)** - Fastest way to get running

### For Backend Details
👉 **[backend/BACKEND_README.md](./backend/BACKEND_README.md)** - Complete documentation

### For API Testing
👉 **[backend/API_TESTING_GUIDE.md](./backend/API_TESTING_GUIDE.md)** - Test all endpoints

### For Frontend Integration
👉 **[FRONTEND_INTEGRATION.md](./FRONTEND_INTEGRATION.md)** - Connect React to backend

### Complete Summary
👉 **[BACKEND_IMPLEMENTATION_SUMMARY.md](./BACKEND_IMPLEMENTATION_SUMMARY.md)** - What's included

---

## ✨ Features

### 🔐 Authentication
- User registration and login
- JWT token-based auth
- User profiles
- Secure password handling

### 📦 Products
- Product catalog
- Categories and search
- Product reviews
- Ratings system

### 🛒 Shopping
- Shopping cart
- Add/remove items
- Update quantities
- Cart persistence

### 💳 Orders & Payments
- Order creation
- Order tracking
- Stripe payment integration
- Payment verification

### 📧 Notifications
- Order confirmations
- Shipping notifications
- Delivery confirmations
- Professional HTML emails

### 👨‍💼 Admin
- Admin dashboard
- Product management
- Order management
- User management

---

## 🛠️ Tech Stack

### Frontend
- **React** - UI library
- **Vite** - Build tool
- **Axios** - HTTP client
- **React Router** - Navigation
- **Context API** - State management

### Backend
- **Django 4.2+** - Web framework
- **Django REST Framework** - API
- **Stripe** - Payments
- **SQLite/PostgreSQL** - Database
- **JWT** - Authentication

---

## 🔧 Configuration

### Environment Setup

1. **Backend (.env)**
```
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
FRONTEND_URL=http://localhost:5173
```

2. **Frontend (.env)**
```
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_test_...
```

---

## 🚦 Running Everything

### Terminal 1 - Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python manage.py runserver
```
Backend: http://localhost:8000

### Terminal 2 - Frontend
```bash
cd zepto-frontend
npm run dev
```
Frontend: http://localhost:5173

### Terminal 3 - Admin (Optional)
```bash
# Access admin panel
http://localhost:8000/admin
```

---

## 📡 API Endpoints

### Authentication
```
POST   /api/auth/register/
POST   /api/auth/login/
POST   /api/auth/refresh/
GET    /api/auth/profile/
PUT    /api/auth/profile/update/
```

### Products
```
GET    /api/products/
GET    /api/products/{id}/
GET    /api/products/{id}/reviews/
POST   /api/products/{id}/reviews/add/
```

### Cart
```
GET    /api/cart/
POST   /api/cart/
PUT    /api/cart/items/{id}/
DELETE /api/cart/items/{id}/
POST   /api/cart/clear/
```

### Orders
```
GET    /api/orders/
GET    /api/orders/{id}/
POST   /api/orders/create-checkout-session/
POST   /api/orders/verify-payment/
```

### Admin
```
GET    /api/admin/orders/
PUT    /api/admin/orders/{id}/update-status/
POST   /api/admin/products/create/
POST   /api/admin/products/bulk-create/
```

---

## 📋 Setup Checklist

### Backend
- [ ] Python 3.8+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] .env file configured
- [ ] Migrations run
- [ ] Superuser created
- [ ] Sample products loaded
- [ ] Server running on 8000

### Frontend
- [ ] Node.js installed
- [ ] npm dependencies installed
- [ ] .env configured
- [ ] Dev server running on 5173

### Integration
- [ ] CORS configured
- [ ] API client setup
- [ ] Authentication working
- [ ] Cart integration complete
- [ ] Checkout flow tested

---

## 🧪 Testing

### Backend Testing
```bash
# Test with curl
curl http://localhost:8000/api/products/

# Test with Postman
[Import the API documentation]

# See API_TESTING_GUIDE.md for full examples
```

### Frontend Testing
```bash
# All components already configured for API calls
# See FRONTEND_INTEGRATION.md for integration examples
```

---

## 🐛 Troubleshooting

### Backend Won't Start
```bash
# Clear cache
rm -rf __pycache__/
# Reset database
rm db.sqlite3
python manage.py migrate
# Run again
python manage.py runserver
```

### CORS Errors
- Check `CORS_ALLOWED_ORIGINS` in backend/settings.py
- Add frontend URL: `http://localhost:5173`

### Port Conflicts
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 5173
lsof -ti:5173 | xargs kill -9
```

### Authentication Not Working
- Verify JWT tokens are being stored
- Check Authorization header format: `Bearer {token}`
- Test login endpoint first

---

## 📦 Deployment

### Backend Deployment
1. Use PostgreSQL instead of SQLite
2. Set `DEBUG=False`
3. Use Gunicorn or similar
4. Enable HTTPS
5. See BACKEND_README.md for details

### Frontend Deployment
1. Run `npm run build`
2. Deploy `dist/` folder to hosting
3. Update API_URL to production backend

---

## 📞 Support

### For Backend Questions
See `backend/BACKEND_README.md`

### For API Testing
See `backend/API_TESTING_GUIDE.md`

### For Frontend Integration
See `FRONTEND_INTEGRATION.md`

### For Complete Summary
See `BACKEND_IMPLEMENTATION_SUMMARY.md`

---

## 📄 License

Proprietary software for Zepto E-commerce Platform.

---

## 🎯 Next Steps

1. **Read:** `QUICK_START.md`
2. **Setup:** Run setup script or manual setup
3. **Test:** Follow API_TESTING_GUIDE.md
4. **Integrate:** Follow FRONTEND_INTEGRATION.md
5. **Deploy:** Configure production settings

---

## ✅ What You Get

✅ Complete Django REST backend with 30+ endpoints
✅ JWT authentication system
✅ Product management and reviews
✅ Shopping cart system
✅ Order management with 7 status levels
✅ Stripe payment integration
✅ Automated email notifications
✅ Admin dashboard
✅ Complete documentation
✅ Setup scripts
✅ API testing guide
✅ Frontend integration guide
✅ Production-ready code

---

## 🚀 Ready to Start?

👉 **[Read QUICK_START.md](./QUICK_START.md) now!**

---

Last Updated: February 2026
