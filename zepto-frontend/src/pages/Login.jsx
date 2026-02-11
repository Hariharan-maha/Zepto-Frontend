import { useState, useContext } from "react";
import { useNavigate } from "react-router-dom";
import { CartContext } from "../context/CartContext";
import "./Login.css";

export default function Login() {
  const navigate = useNavigate();
  const { setUser } = useContext(CartContext);
  const [isRegister, setIsRegister] = useState(false);
  const [formData, setFormData] = useState({
    email: "",
    password: "",
    confirmPassword: ""
  });

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    if (isRegister && formData.password !== formData.confirmPassword) {
      alert("Passwords don't match!");
      return;
    }

    if (!formData.email || !formData.password) {
      alert("Please fill in all fields");
      return;
    }

    setUser({
      email: formData.email,
      name: formData.email.split("@")[0]
    });

    alert(isRegister ? "Account created successfully!" : "Logged in successfully!");
    navigate("/");
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <div className="login-box">
          <div className="logo-section">
            <span className="logo-icon">🛒</span>
            <h1>Zepto</h1>
          </div>

          <h2>{isRegister ? "Create Account" : "Login"}</h2>
          <p className="subtitle">
            {isRegister
              ? "Join us for fresh groceries in 10 minutes"
              : "Get access to exclusive deals and fast delivery"}
          </p>

          <form onSubmit={handleSubmit} className="login-form">
            <div className="form-group">
              <label>Email Address</label>
              <input
                type="email"
                name="email"
                value={formData.email}
                onChange={handleInputChange}
                placeholder="your@email.com"
                required
              />
            </div>

            <div className="form-group">
              <label>Password</label>
              <input
                type="password"
                name="password"
                value={formData.password}
                onChange={handleInputChange}
                placeholder="••••••••"
                required
              />
            </div>

            {isRegister && (
              <div className="form-group">
                <label>Confirm Password</label>
                <input
                  type="password"
                  name="confirmPassword"
                  value={formData.confirmPassword}
                  onChange={handleInputChange}
                  placeholder="••••••••"
                  required
                />
              </div>
            )}

            <button type="submit" className="login-btn">
              {isRegister ? "Create Account" : "Login"}
            </button>
          </form>

          <div className="or-divider">
            <span>OR</span>
          </div>

          <button className="social-btn google">
            <span>🔍</span> Login with Google
          </button>

          <button className="social-btn apple">
            <span>🍎</span> Login with Apple
          </button>

          <div className="toggle-form">
            <p>
              {isRegister ? "Already have an account?" : "Don't have an account?"}
              <button
                type="button"
                onClick={() => setIsRegister(!isRegister)}
                className="toggle-btn"
              >
                {isRegister ? "Login" : "Sign Up"}
              </button>
            </p>
          </div>

          <div className="guest-option">
            <button
              type="button"
              onClick={() => navigate("/")}
              className="guest-btn"
            >
              Continue as Guest
            </button>
          </div>
        </div>

        <div className="login-illustration">
          <div className="floating-icons">
            <div className="float-item">🥬</div>
            <div className="float-item delay-1">🍎</div>
            <div className="float-item delay-2">🥕</div>
            <div className="float-item delay-3">🍊</div>
          </div>
          <h2>Fresh Groceries in 10 Minutes!</h2>
          <p>Order now and get instant delivery</p>
        </div>
      </div>
    </div>
  );
}
