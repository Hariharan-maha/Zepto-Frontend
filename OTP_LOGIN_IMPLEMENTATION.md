# OTP-Based Login System Implementation

## Overview
This document describes the new One-Time Password (OTP) based authentication system that has been implemented for user registration and login.

## Features Implemented

### 1. **Backend (Django)**

#### New Models
- **OTP Model** (`api/models.py`)
  - Stores OTP codes for user verification
  - Auto-generates 6-digit OTP codes
  - Tracks OTP expiration (10 minutes)
  - Prevents brute force attacks (5 attempt limit)
  - Links OTP to user email and user account

- **Enhanced UserProfile Model**
  - Added detailed address fields:
    - `address_line1`, `address_line2`
    - `city`, `state`, `zip_code`, `country`
  - Added `is_verified` field to track email verification status
  - Backward compatible with existing `address` field

#### New API Endpoints

1. **Send OTP** - `POST /api/auth/send-otp/`
   - Request Body:
     ```json
     {
       "email": "user@example.com",
       "full_name": "John Doe" (optional)
     }
     ```
   - Response: Confirms OTP sent, expires in 10 minutes
   - Also validates that email is not already registered

2. **Verify OTP** - `POST /api/auth/verify-otp/`
   - Request Body:
     ```json
     {
       "email": "user@example.com",
       "otp_code": "123456"
     }
     ```
   - Response: Marks OTP as verified
   - Checks for expiration and attempt limits

3. **Register with OTP** - `POST /api/auth/register-with-otp/`
   - Request Body:
     ```json
     {
       "email": "user@example.com",
       "username": "johndoe",
       "first_name": "John",
       "last_name": "Doe",
       "password": "secure_password",
       "password2": "secure_password",
       "phone": "+1234567890",
       "address_line1": "123 Main St",
       "address_line2": "Apt 4B",
       "city": "New York",
       "state": "NY",
       "zip_code": "10001",
       "country": "USA"
     }
     ```
   - Response: Access and refresh tokens + user data
   - Requires verified OTP first

4. **Login with OTP** - `POST /api/auth/login-with-otp/`
   - Request Body:
     ```json
     {
       "email": "user@example.com",
       "otp_code": "123456"
     }
     ```
   - Response: Access and refresh tokens + user data
   - For existing users who prefer OTP login

#### Email Configuration
- Emails are sent using Django's email backend
- In development: Console backend (prints to terminal)
- In production: Configure SMTP settings in `.env`
  ```
  EMAIL_HOST=smtp.gmail.com
  EMAIL_PORT=587
  EMAIL_HOST_USER=your_email@gmail.com
  EMAIL_HOST_PASSWORD=your_app_password
  EMAIL_USE_TLS=True
  ```

### 2. **Frontend (React)**

#### New Component: LoginOTP (`src/pages/LoginOTP.jsx`)
A comprehensive login/registration page with multiple authentication flows:

**Auth Flows:**

1. **Register with OTP**
   - User enters email and personal information
   - Receives OTP via email
   - Verifies OTP
   - Completes registration with address details
   - Automatically logs in after registration

2. **Login with OTP**
   - User enters existing account email
   - Receives OTP via email
   - Verifies OTP and logs in

3. **Traditional Password Login**
   - Fallback option for users who prefer password-based login
   - Compatible with existing accounts

**Features:**
- Step-based UI with progress (choice -> register/login -> OTP verification)
- Real-time OTP timer (10 minutes expiration)
- Attempt tracking with remaining attempts display
- Form validation and error handling
- Success/error messages
- Loading states for better UX
- Responsive design (mobile-friendly)

#### State Management
- Uses React hooks (useState, useContext, useEffect)
- Integrates with CartContext for user state
- Stores JWT tokens in localStorage
  - `access_token`: For API requests
  - `refresh_token`: For token refresh

#### Updated Styling
- Enhanced CSS with OTP-specific styles
- Color scheme maintains gradient theme
- Mobile-responsive layout
- Smooth transitions and animations

## Database Changes

### Migration Created
- `api/migrations/0001_initial.py`
- Creates OTP table with proper indexes
- Adds new fields to UserProfile
- Run migrations with: `python manage.py migrate`

### Fields Added to UserProfile
```python
address_line1 = CharField(max_length=255)
address_line2 = CharField(max_length=255)
city = CharField(max_length=100)
state = CharField(max_length=100)
zip_code = CharField(max_length=20)
country = CharField(max_length=100)
is_verified = BooleanField(default=False)
```

## Security Features

1. **OTP Expiration**
   - Each OTP expires after 10 minutes
   - Automatic cleanup of expired OTPs

2. **Brute Force Protection**
   - Maximum 5 failed attempts per OTP
   - User-friendly remaining attempts display
   - Forced to request new OTP after 5 failures

3. **Email Verification**
   - Users must verify email before registration
   - Prevents fake/invalid email accounts

4. **Password Strength**
   - Minimum 6 characters required
   - Stored securely using Django's password hashing
   - Password confirmation required on registration

5. **JWT Tokens**
   - Secure JSON Web Token authentication
   - Access token lifetime: 1 day
   - Refresh token lifetime: 7 days
   - Tokens stored in localStorage (or secure storage in production)

## How to Test

### 1. Backend Testing

**Setup:**
```bash
cd backend
python manage.py migrate
python manage.py runserver
```

**Test Send OTP:**
```bash
curl -X POST http://localhost:8000/api/auth/send-otp/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "full_name": "Test User"
  }'
```

**Check OTP (in console output):**
- Django console backend will print the OTP

**Test Verify OTP:**
```bash
curl -X POST http://localhost:8000/api/auth/verify-otp/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "otp_code": "123456"
  }'
```

**Test Registration:**
```bash
curl -X POST http://localhost:8000/api/auth/register-with-otp/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "first_name": "Test",
    "last_name": "User",
    "password": "testpass123",
    "password2": "testpass123",
    "phone": "+1234567890",
    "address_line1": "123 Main St",
    "city": "New York",
    "state": "NY",
    "zip_code": "10001",
    "country": "USA"
  }'
```

### 2. Frontend Testing

**Setup:**
```bash
cd zepto-frontend
npm install
npm run dev
```

**Test Flow:**
1. Navigate to http://localhost:5173/login
2. Click "Create New Account"
3. Enter email, personal info, and address
4. Click "Send OTP to Email"
5. Check backend console for OTP code
6. Enter OTP in verification field
7. Complete registration and verify successful login

## API Response Examples

### Successful OTP Send
```json
{
  "message": "OTP sent successfully",
  "email": "user@example.com",
  "expires_in_minutes": 10
}
```

### Successful OTP Verification
```json
{
  "message": "OTP verified successfully",
  "email": "user@example.com",
  "verified": true
}
```

### Successful Registration
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "first_name": "Test",
    "last_name": "User"
  },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### Successful Login
```json
{
  "message": "Login successful",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "first_name": "Test",
    "last_name": "User"
  },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

## Error Handling

### Common Error Responses

1. **Email Already Registered**
   ```json
   {
     "error": "Email already registered. Please login instead."
   }
   ```

2. **Invalid OTP**
   ```json
   {
     "error": "Invalid OTP code",
     "attempts_remaining": 3
   }
   ```

3. **OTP Expired**
   ```json
   {
     "error": "OTP has expired. Please request a new one."
   }
   ```

4. **Too Many Attempts**
   ```json
   {
     "error": "Too many failed attempts. Please request a new OTP."
   }
   ```

## Integration with Existing Features

- ✅ Compatible with existing cart system
- ✅ Works with existing product listing
- ✅ Integrates with JWT authentication
- ✅ UserProfile data stored in database
- ✅ User data persists across sessions with tokens
- ✅ Compatible with existing order system

## File Changes Summary

### Backend Files
- `api/models.py` - Added OTP model, enhanced UserProfile
- `api/serializers.py` - Added OTP serializers
- `api/views.py` - Added OTP API endpoints
- `api/urls.py` - Added OTP URL routes
- `zepto_backend/settings.py` - Email configuration (already set)
- `requirements.txt` - Dependencies (already satisfied)

### Frontend Files
- `src/pages/LoginOTP.jsx` - New OTP login component
- `src/pages/Login.css` - Enhanced styles for OTP features
- `src/App.jsx` - Updated to use new LoginOTP component
- `package.json` - Added axios (npm install axios)

## Next Steps / Enhancements

1. **Email Service Integration**
   - Set up real email service (Gmail, SendGrid, etc.)
   - Configure environment variables for production

2. **Session Management**
   - Implement token refresh mechanism
   - Add logout functionality
   - Handle token expiration gracefully

3. **Additional Security**
   - Rate limiting for OTP requests
   - HTTPS enforcement
   - Secure token storage (use httpOnly cookies)

4. **User Experience**
   - Add "Remember Me" functionality
   - Social login integration
   - Password reset via OTP

5. **Analytics**
   - Track successful/failed login attempts
   - Monitor OTP request patterns
   - User registration metrics

## Support

For issues or questions about the OTP implementation:
1. Check backend console for OTP codes during development
2. Verify email configuration in settings.py
3. Check network requests in browser DevTools
4. Review API response messages for detailed error info

---

**Last Updated:** February 9, 2026
**Backend Framework:** Django 4.2+
**Frontend Framework:** React 19.2+
**Authentication:** JWT (JSON Web Token)
