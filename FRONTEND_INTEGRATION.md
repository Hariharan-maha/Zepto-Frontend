# Zepto Frontend - Backend Integration Guide

## API Configuration

### 1. Create API Client

Create `zepto-frontend/src/api/client.js`:

```javascript
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle token refresh
client.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const refreshToken = localStorage.getItem('refresh_token');
      try {
        const response = await axios.post(`${API_BASE_URL}/auth/refresh/`, {
          refresh: refreshToken,
        });
        localStorage.setItem('access_token', response.data.access);
        originalRequest.headers.Authorization = `Bearer ${response.data.access}`;
        return client(originalRequest);
      } catch (err) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(err);
      }
    }
    return Promise.reject(error);
  }
);

export default client;
```

### 2. Environment Setup

Create `.env` in `zepto-frontend/`:

```
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_test_xxx
```

---

## Authentication Integration

### Login Service

Create `zepto-frontend/src/api/auth.js`:

```javascript
import client from './client';

export const authAPI = {
  // Register
  register: async (data) => {
    const response = await client.post('/auth/register/', data);
    localStorage.setItem('access_token', response.data.access);
    localStorage.setItem('refresh_token', response.data.refresh);
    return response.data;
  },

  // Login
  login: async (username, password) => {
    const response = await client.post('/auth/login/', { username, password });
    localStorage.setItem('access_token', response.data.access);
    localStorage.setItem('refresh_token', response.data.refresh);
    return response.data;
  },

  // Logout
  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  },

  // Get Profile
  getProfile: async () => {
    return await client.get('/auth/profile/');
  },

  // Update Profile
  updateProfile: async (data) => {
    return await client.put('/auth/profile/update/', data);
  },
};
```

### Update Login Component

Update `zepto-frontend/src/pages/Login.jsx`:

```jsx
import { useState } from 'react';
import { authAPI } from '../api/auth';
import { useNavigate } from 'react-router-dom';

export default function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      await authAPI.login(username, password);
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.error || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <form onSubmit={handleSubmit}>
        <h2>Login</h2>
        {error && <p className="error">{error}</p>}
        <input
          type="text"
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          required
        />
        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
        <button type="submit" disabled={loading}>
          {loading ? 'Logging in...' : 'Login'}
        </button>
      </form>
    </div>
  );
}
```

---

## Products Integration

### Products Service

Create `zepto-frontend/src/api/products.js`:

```javascript
import client from './client';

export const productsAPI = {
  // Get all products
  getAll: async (category = null) => {
    const params = category ? `?category=${category}` : '';
    return await client.get(`/products/${params}`);
  },

  // Get product details
  getById: async (id) => {
    return await client.get(`/products/${id}/`);
  },

  // Get reviews
  getReviews: async (productId) => {
    return await client.get(`/products/${productId}/reviews/`);
  },

  // Add review
  addReview: async (productId, data) => {
    return await client.post(`/products/${productId}/reviews/add/`, data);
  },
};
```

### Update Home Component

Update `zepto-frontend/src/pages/Home.jsx`:

```jsx
import { useEffect, useState } from 'react';
import { productsAPI } from '../api/products';
import ProductCard from '../components/ProductCard';

export default function Home() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchProducts = async () => {
      try {
        const response = await productsAPI.getAll();
        setProducts(response.data);
      } catch (error) {
        console.error('Error fetching products:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchProducts();
  }, []);

  if (loading) return <div>Loading...</div>;

  return (
    <div className="home">
      <h1>Products</h1>
      <div className="products-grid">
        {products.map((product) => (
          <ProductCard key={product.id} product={product} />
        ))}
      </div>
    </div>
  );
}
```

---

## Shopping Cart Integration

### Cart Service

Create `zepto-frontend/src/api/cart.js`:

```javascript
import client from './client';

export const cartAPI = {
  // Get cart
  getCart: async () => {
    return await client.get('/cart/');
  },

  // Add to cart
  addItem: async (productId, quantity = 1) => {
    return await client.post('/cart/', { product_id: productId, quantity });
  },

  // Update item quantity
  updateItem: async (itemId, quantity) => {
    return await client.put(`/cart/items/${itemId}/`, { quantity });
  },

  // Remove from cart
  removeItem: async (itemId) => {
    return await client.delete(`/cart/items/${itemId}/`);
  },

  // Clear cart
  clearCart: async () => {
    return await client.post('/cart/clear/');
  },
};
```

### Update CartContext

Update `zepto-frontend/src/context/CartContext.jsx` to use backend:

```jsx
import { createContext, useState, useEffect } from 'react';
import { cartAPI } from '../api/cart';

export const CartContext = createContext();

export function CartProvider({ children }) {
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);

  // Load cart on mount
  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      loadCart();
    } else {
      setLoading(false);
    }
  }, []);

  const loadCart = async () => {
    try {
      const response = await cartAPI.getCart();
      setCart(response.data);
    } catch (error) {
      console.error('Error loading cart:', error);
    } finally {
      setLoading(false);
    }
  };

  const addToCart = async (productId, quantity = 1) => {
    try {
      const response = await cartAPI.addItem(productId, quantity);
      setCart(response.data);
    } catch (error) {
      console.error('Error adding to cart:', error);
    }
  };

  const updateQuantity = async (itemId, quantity) => {
    try {
      const response = await cartAPI.updateItem(itemId, quantity);
      setCart(response.data);
    } catch (error) {
      console.error('Error updating cart:', error);
    }
  };

  const removeFromCart = async (itemId) => {
    try {
      const response = await cartAPI.removeItem(itemId);
      setCart(response.data);
    } catch (error) {
      console.error('Error removing from cart:', error);
    }
  };

  const clearCart = async () => {
    try {
      const response = await cartAPI.clearCart();
      setCart(response.data);
    } catch (error) {
      console.error('Error clearing cart:', error);
    }
  };

  return (
    <CartContext.Provider
      value={{
        cart,
        loading,
        addToCart,
        updateQuantity,
        removeFromCart,
        clearCart,
      }}
    >
      {children}
    </CartContext.Provider>
  );
}
```

---

## Checkout & Payment Integration

### Orders Service

Create `zepto-frontend/src/api/orders.js`:

```javascript
import client from './client';

export const ordersAPI = {
  // Create checkout session
  createCheckoutSession: async (data) => {
    return await client.post('/orders/create-checkout-session/', data);
  },

  // Verify payment
  verifyPayment: async (sessionId, orderId) => {
    return await client.post('/orders/verify-payment/', {
      session_id: sessionId,
      order_id: orderId,
    });
  },

  // Get user orders
  getOrders: async () => {
    return await client.get('/orders/');
  },

  // Get order details
  getOrderDetails: async (orderId) => {
    return await client.get(`/orders/${orderId}/`);
  },
};
```

### Update Shipping Component

Update `zepto-frontend/src/pages/Shipping.jsx`:

```jsx
import { useState } from 'react';
import { loadStripe } from '@stripe/js';
import { ordersAPI } from '../api/orders';
import { useCart } from '../context/CartContext';

const stripePromise = loadStripe(
  process.env.REACT_APP_STRIPE_PUBLISHABLE_KEY
);

export default function Shipping() {
  const { cart } = useCart();
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    address: '',
    city: '',
    state: '',
    zip_code: '',
    country: '',
  });
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      // Create checkout session
      const items = cart.items.map((item) => ({
        product: item.product.id,
        quantity: item.quantity,
      }));

      const response = await ordersAPI.createCheckoutSession({
        ...formData,
        items,
      });

      // Redirect to Stripe checkout
      const stripe = await stripePromise;
      await stripe.redirectToCheckout({
        sessionId: response.data.sessionId,
      });
    } catch (error) {
      console.error('Error processing checkout:', error);
      alert('Error processing order');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="shipping">
      <h2>Shipping Information</h2>
      <form onSubmit={handleSubmit}>
        <input
          type="text"
          name="first_name"
          placeholder="First Name"
          value={formData.first_name}
          onChange={handleChange}
          required
        />
        <input
          type="text"
          name="last_name"
          placeholder="Last Name"
          value={formData.last_name}
          onChange={handleChange}
          required
        />
        <input
          type="email"
          name="email"
          placeholder="Email"
          value={formData.email}
          onChange={handleChange}
          required
        />
        <input
          type="tel"
          name="phone"
          placeholder="Phone"
          value={formData.phone}
          onChange={handleChange}
          required
        />
        <input
          type="text"
          name="address"
          placeholder="Address"
          value={formData.address}
          onChange={handleChange}
          required
        />
        <input
          type="text"
          name="city"
          placeholder="City"
          value={formData.city}
          onChange={handleChange}
          required
        />
        <input
          type="text"
          name="state"
          placeholder="State"
          value={formData.state}
          onChange={handleChange}
          required
        />
        <input
          type="text"
          name="zip_code"
          placeholder="Zip Code"
          value={formData.zip_code}
          onChange={handleChange}
          required
        />
        <input
          type="text"
          name="country"
          placeholder="Country"
          value={formData.country}
          onChange={handleChange}
          required
        />
        <button type="submit" disabled={loading}>
          {loading ? 'Processing...' : 'Continue to Payment'}
        </button>
      </form>
    </div>
  );
}
```

### Order Confirmation Page

Create `zepto-frontend/src/pages/OrderConfirmation.jsx`:

```jsx
import { useEffect, useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { ordersAPI } from '../api/orders';

export default function OrderConfirmation() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [status, setStatus] = useState('verifying');

  useEffect(() => {
    const verifyPayment = async () => {
      const sessionId = searchParams.get('session_id');
      const orderId = searchParams.get('order_id');

      if (!sessionId || !orderId) {
        setStatus('error');
        setLoading(false);
        return;
      }

      try {
        const response = await ordersAPI.verifyPayment(sessionId, orderId);
        setOrder(response.data);
        setStatus('success');
      } catch (error) {
        console.error('Payment verification failed:', error);
        setStatus('error');
      } finally {
        setLoading(false);
      }
    };

    verifyPayment();
  }, [searchParams]);

  if (loading) return <div>Verifying payment...</div>;

  if (status === 'error') {
    return (
      <div className="error-message">
        <h2>Payment Verification Failed</h2>
        <button onClick={() => navigate('/cart')}>Back to Cart</button>
      </div>
    );
  }

  return (
    <div className="confirmation">
      <h2>✓ Order Confirmed!</h2>
      <div className="order-details">
        <p>
          <strong>Order ID:</strong> {order.order_id}
        </p>
        <p>
          <strong>Total:</strong> ${(order.total_cents / 100).toFixed(2)}
        </p>
        <p>
          <strong>Status:</strong> {order.status}
        </p>
        <p>We'll send a confirmation email to {order.email}</p>
      </div>
      <button onClick={() => navigate('/')}>Continue Shopping</button>
    </div>
  );
}
```

---

## Common Tasks

### Check if User is Logged In

```javascript
const isLoggedIn = !!localStorage.getItem('access_token');
```

### Get Current User

```javascript
const user = JSON.parse(localStorage.getItem('user'));
```

### Handle 401 Errors

The axios interceptor automatically handles token refresh.

### Display Cart Total

```javascript
const cartTotal = cart?.total || 0;
const cartTotalUSD = (cartTotal / 100).toFixed(2);
```

---

## Testing

### Test with Mock Data

```javascript
// Mock products while backend is loading
const mockProducts = [
  {
    id: 1,
    name: 'iPhone 15',
    price_cents: 99999,
    image: 'https://via.placeholder.com/300',
  },
];
```

### API Errors

```javascript
try {
  // API call
} catch (error) {
  if (error.response?.status === 401) {
    // Redirect to login
  } else if (error.response?.status === 404) {
    // Resource not found
  } else {
    // Generic error
  }
}
```

---

## Environment Variables

Add to `zepto-frontend/.env`:

```
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_test_xxx
```

---

## Troubleshooting

### CORS Errors

If you see CORS errors, make sure:
- Backend is running (`python manage.py runserver`)
- `CORS_ALLOWED_ORIGINS` includes your frontend URL

### 401 Unauthorized

- Check if token is stored in localStorage
- Try logging in again
- Check token expiration

### Cart Not Loading

- Make sure user is authenticated
- Check if backend Cart API is working

### Payment Not Processing

- Verify Stripe keys are correct
- Check browser console for errors
- Use Stripe test card: `4242 4242 4242 4242`

---

## Next Steps

1. ✅ Setup API client
2. ✅ Integrate authentication
3. ✅ Connect products
4. ✅ Integrate shopping cart
5. ✅ Setup Stripe checkout
6. ✅ Test full flow

For more details, see the backend documentation files.
