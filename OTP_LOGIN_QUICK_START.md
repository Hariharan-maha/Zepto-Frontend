# OTP Login System - Quick Start Guide

## What Was Implemented

A complete OTP-based authentication system for user registration and login with the following features:

✅ **Email-based OTP verification**
✅ **User registration with detailed address information**
✅ **Secure OTP endpoints with expiration and brute-force protection**
✅ **Modern, responsive login UI with step-by-step flow**
✅ **Database integration for user profiles and OTP tracking**
✅ **JWT token-based authentication**
✅ **Error handling and user feedback**

## Quick Setup

### 1. Backend Setup

```bash
cd backend

# Migrations already created and applied
# Just start the server
python manage.py runserver
```

The backend will run on: `http://localhost:8000`

### 2. Frontend Setup

```bash
cd zepto-frontend

# Install dependencies (axios already added)
npm install
npm run dev
```

The frontend will run on: `http://localhost:5173`

## Testing the OTP System

### Method 1: Using Frontend UI (Recommended)

1. Go to `http://localhost:5173/login`
2. Click **"Create New Account"**
3. Fill in the form:
   - Email: test123@example.com
   - Username: testuser123
   - First/Last Name: Test User
   - Address: 123 Main St, New York, NY 10001, USA
   - Password: TestPass123
4. Click **"Send OTP to Email"**
5. **Check the backend terminal** - OTP will be printed there (e.g., "123456")
6. Copy the OTP and paste it in the verification field
7. Click **"Verify OTP & Register"**
8. Success! You'll be logged in automatically

### Method 2: Using Postman/cURL (API Testing)

**Step 1: Send OTP**
```bash
POST http://localhost:8000/api/auth/send-otp/

{
  "email": "test@example.com",
  "full_name": "Test User"
}
```

**Step 2: Verify OTP**
```bash
POST http://localhost:8000/api/auth/verify-otp/

{
  "email": "test@example.com",
  "otp_code": "123456"  # From backend console
}
```

**Step 3: Register User**
```bash
POST http://localhost:8000/api/auth/register-with-otp/

{
  "email": "test@example.com",
  "username": "testuser",
  "first_name": "Test",
  "last_name": "User",
  "password": "TestPass123",
  "password2": "TestPass123",
  "phone": "+1234567890",
  "address_line1": "123 Main St",
  "address_line2": "Apt 4B",
  "city": "New York",
  "state": "NY",
  "zip_code": "10001",
  "country": "USA"
}
```

**Step 4: Login with OTP (For Existing Users)**
```bash
POST http://localhost:8000/api/auth/login-with-otp/

{
  "email": "test@example.com",
  "otp_code": "654321"  # New OTP from Step 1
}
```

## Key Features of the Implementation

### OTP Verification
- 6-digit numeric code
- 10-minute expiration
- 5 maximum attempts
- Email-based delivery

### User Data Storage
- Full address information captured during registration
- Phone number storage
- First/Last name fields
- Email verification status tracked

### Database Structure
```
Users Table (Django built-in)
├── username
├── email
├── password (hashed)
├── first_name
└── last_name

UserProfile Table
├── user (FK)
├── phone
├── address_line1
├── address_line2
├── city
├── state
├── zip_code
├── country
├── is_verified
└── timestamps

OTP Table
├── email
├── otp_code
├── is_verified
├── created_at
├── expires_at
├── attempts
└── user (FK)
```

## Frontend Login Flows

### For New Users
```
1. Click "Create New Account"
   ↓
2. Enter personal & address info
   ↓
3. Click "Send OTP to Email"
   ↓
4. Receive OTP in email (console in dev)
   ↓
5. Enter OTP in verification field
   ↓
6. Complete registration
   ↓
7. Automatically logged in
```

### For Existing Users (OTP Login)
```
1. Click "Login to Existing Account"
   ↓
2. Choose "Login with OTP"
   ↓
3. Enter email
   ↓
4. Click "Send OTP"
   ↓
5. Receive OTP
   ↓
6. Enter OTP
   ↓
7. Logged in successfully
```

### Traditional Password Login
```
1. Click "Login to Existing Account"
   ↓
2. Choose "Login with Password"
   ↓
3. Enter email & password
   ↓
4. Logged in
```

## Where Your Data Is Stored

All user information is stored in the SQLite database at:
```
backend/db.sqlite3
```

### Tables Created:
- `api_user` - User accounts
- `api_userprofile` - User address and details
- `api_otp` - OTP verification records

## Development Features

### Console Output
When you send an OTP in development, check the Django console:
```
[12:34:56] 
Hello Test User,

Your One-Time Password (OTP) for registration is: 123456

This OTP will expire in 10 minutes.

Best regards,
Zepto Team
```

### Database Access
To view stored data:
```bash
cd backend
python manage.py shell

# In Python shell:
from api.models import OTP, UserProfile
from django.contrib.auth.models import User

# View all users
User.objects.all()

# View OTPs
OTP.objects.all()

# View profiles
UserProfile.objects.all()
```

## API Documentation

### Available Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/auth/send-otp/` | Request OTP |
| POST | `/api/auth/verify-otp/` | Verify OTP code |
| POST | `/api/auth/register-with-otp/` | Complete registration |
| POST | `/api/auth/login-with-otp/` | Login with OTP |
| POST | `/api/auth/login/` | Traditional password login |
| GET | `/api/auth/profile/` | Get user profile |
| PUT | `/api/auth/profile/update/` | Update profile |

## Error Messages & Solutions

| Error | Solution |
|-------|----------|
| "Email already registered" | Use different email or login instead |
| "Invalid OTP code" | Check console for correct code |
| "OTP has expired" | Request new OTP (10 min expiration) |
| "Too many failed attempts" | Request new OTP after 5 failures |
| "Email already exists" | Register uses unique email validation |

## Important Notes

1. **Email Service**: In development, OTPs print to console. For production, configure real email service in `.env`
2. **Security**: All passwords are hashed using Django's default PBKDF2 algorithm
3. **Tokens**: JWT tokens are stored in localStorage (consider secure storage for production)
4. **CORS**: Already configured for localhost:3000 and localhost:5173

## Files Modified

### Backend
- `api/models.py` - OTP and UserProfile models
- `api/views.py` - OTP endpoints
- `api/serializers.py` - OTP serializers
- `api/urls.py` - OTP routes
- `api/migrations/0001_initial.py` - Database changes

### Frontend
- `src/pages/LoginOTP.jsx` - New OTP login component
- `src/pages/Login.css` - Enhanced styles
- `src/App.jsx` - Route import updated
- `package.json` - axios added

## Next Steps

1. **Test Registration Flow**
   - Register a new user with OTP
   - Verify data appears in database

2. **Test Login Flow**
   - Try OTP login for existing user
   - Try password login as fallback

3. **Verify Data Storage**
   - Check that address information is saved
   - Confirm user profile creation

4. **Production Setup**
   - Configure real email service
   - Set secure token storage
   - Enable HTTPS
   - Update CORS settings for production domain

## Troubleshooting

**Issue**: OTP not appearing in console
- Check Django server terminal is running in foreground
- Try sending another OTP

**Issue**: Frontend can't connect to backend
- Ensure both servers are running
- Check CORS is enabled (it is by default)
- Verify backend URL is correct (http://localhost:8000)

**Issue**: Registration not working
- Verify OTP was verified first
- Check all required fields are filled
- Look for validation error messages

---

**Ready to test?** Start both servers and visit the login page! 🚀
