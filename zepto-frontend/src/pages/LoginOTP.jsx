import { useState, useContext, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { CartContext } from "../context/CartContext";
import "./Login.css";
import axios from "axios";

const API_BASE_URL = "http://localhost:8000/api";

export default function LoginOTP() {
  const navigate = useNavigate();
  const { setUser } = useContext(CartContext);
  
  // State management
  const [step, setStep] = useState("choice"); // choice, register, login, otp_register, otp_login
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [otpTimer, setOtpTimer] = useState(0);
  
  // Registration form
  const [registerData, setRegisterData] = useState({
    email: "",
    username: "",
    first_name: "",
    last_name: "",
    password: "",
    password2: "",
    phone: "",
    address_line1: "",
    address_line2: "",
    city: "",
    state: "",
    zip_code: "",
    country: ""
  });
  
  // Login form
  const [loginData, setLoginData] = useState({
    email: "",
    password: ""
  });
  
  // OTP form
  const [otpData, setOtpData] = useState({
    email: "",
    otp_code: ""
  });

  // Timer for OTP expiration
  useEffect(() => {
    if (otpTimer > 0) {
      const interval = setTimeout(() => setOtpTimer(otpTimer - 1), 1000);
      return () => clearTimeout(interval);
    }
  }, [otpTimer]);

  // Handle input changes
  const handleRegisterChange = (e) => {
    const { name, value } = e.target;
    setRegisterData(prev => ({ ...prev, [name]: value }));
    setError("");
  };

  const handleLoginChange = (e) => {
    const { name, value } = e.target;
    setLoginData(prev => ({ ...prev, [name]: value }));
    setError("");
  };

  const handleOtpChange = (e) => {
    const { name, value } = e.target;
    if (name === "otp_code") {
      // Allow only digits and max 6 characters
      if (/^\d*$/.test(value) && value.length <= 6) {
        setOtpData(prev => ({ ...prev, [name]: value }));
      }
    } else {
      setOtpData(prev => ({ ...prev, [name]: value }));
    }
    setError("");
  };

  // Request OTP for registration
  const handleSendOtpRegister = async () => {
    if (!registerData.email) {
      setError("Please enter email");
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/send-otp/`, {
        email: registerData.email,
        full_name: `${registerData.first_name} ${registerData.last_name}`.trim()
      });

      setSuccessMessage("OTP sent to your email!");
      setOtpData({ ...otpData, email: registerData.email });
      setOtpSent(true);
      setOtpTimer(600); // 10 minutes
      setStep("otp_register");
      setTimeout(() => setSuccessMessage(""), 3000);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to send OTP. Try again.");
    } finally {
      setIsLoading(false);
    }
  };

  // Verify OTP for registration
  const handleVerifyOtpRegister = async () => {
    if (!otpData.otp_code) {
      setError("Please enter OTP");
      return;
    }

    setIsLoading(true);
    try {
      await axios.post(`${API_BASE_URL}/auth/verify-otp/`, {
        email: otpData.email,
        otp_code: otpData.otp_code
      });

      setSuccessMessage("OTP verified successfully!");
      setTimeout(() => setSuccessMessage(""), 2000);
      
      // Now register the user with OTP verified
      await handleCompleteRegistration();
    } catch (err) {
      setError(err.response?.data?.error || "Invalid OTP. Try again.");
    } finally {
      setIsLoading(false);
    }
  };

  // Complete registration after OTP verification
  const handleCompleteRegistration = async () => {
    if (registerData.password !== registerData.password2) {
      setError("Passwords do not match");
      return;
    }

    if (!registerData.username) {
      setError("Please enter username");
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/register-with-otp/`, {
        email: registerData.email,
        username: registerData.username,
        first_name: registerData.first_name,
        last_name: registerData.last_name,
        password: registerData.password,
        password2: registerData.password2,
        phone: registerData.phone,
        address_line1: registerData.address_line1,
        address_line2: registerData.address_line2,
        city: registerData.city,
        state: registerData.state,
        zip_code: registerData.zip_code,
        country: registerData.country
      });

      // Store tokens
      localStorage.setItem("access_token", response.data.access);
      localStorage.setItem("refresh_token", response.data.refresh);
      
      // Set user context
      const user = response.data.user;
      setUser({
        id: user.id,
        email: user.email,
        username: user.username,
        name: `${user.first_name} ${user.last_name}`.trim() || user.username
      });

      setSuccessMessage("Registration successful!");
      setTimeout(() => {
        navigate("/");
      }, 1500);
    } catch (err) {
      setError(err.response?.data?.error || "Registration failed. Try again.");
    } finally {
      setIsLoading(false);
    }
  };

  // Request OTP for login
  const handleSendOtpLogin = async () => {
    if (!loginData.email) {
      setError("Please enter email");
      return;
    }

    setIsLoading(true);
    try {
      // First, we need to send OTP to the email
      const response = await axios.post(`${API_BASE_URL}/auth/send-otp/`, {
        email: loginData.email
      });

      setSuccessMessage("OTP sent to your email!");
      setOtpData({ ...otpData, email: loginData.email });
      setOtpSent(true);
      setOtpTimer(600);
      setStep("otp_login");
      setTimeout(() => setSuccessMessage(""), 3000);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to send OTP. Try again.");
    } finally {
      setIsLoading(false);
    }
  };

  // Login with OTP
  const handleLoginWithOtp = async () => {
    if (!otpData.otp_code) {
      setError("Please enter OTP");
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/login-with-otp/`, {
        email: otpData.email,
        otp_code: otpData.otp_code
      });

      // Store tokens
      localStorage.setItem("access_token", response.data.access);
      localStorage.setItem("refresh_token", response.data.refresh);
      
      // Set user context
      const user = response.data.user;
      setUser({
        id: user.id,
        email: user.email,
        username: user.username,
        name: `${user.first_name} ${user.last_name}`.trim() || user.username
      });

      setSuccessMessage("Login successful!");
      setTimeout(() => {
        navigate("/");
      }, 1500);
    } catch (err) {
      setError(err.response?.data?.error || "Login failed. Try again.");
    } finally {
      setIsLoading(false);
    }
  };

  // Traditional password login
  const handleTraditionalLogin = async (e) => {
    e.preventDefault();
    if (!loginData.email || !loginData.password) {
      setError("Please fill in all fields");
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/login/`, {
        username: loginData.email,
        password: loginData.password
      });

      localStorage.setItem("access_token", response.data.access);
      localStorage.setItem("refresh_token", response.data.refresh);
      
      const user = response.data.user || { email: loginData.email };
      setUser({
        email: user.email,
        name: user.email.split("@")[0]
      });

      setSuccessMessage("Login successful!");
      setTimeout(() => {
        navigate("/");
      }, 1500);
    } catch (err) {
      setError("Invalid email or password");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <div className="login-box">
          <div className="logo-section">
            <h1 className="logo">🛒 Zepto</h1>
            <p className="tagline">Quick Commerce Delivered</p>
          </div>

          {/* Error and Success Messages */}
          {error && <div className="alert alert-error">{error}</div>}
          {successMessage && <div className="alert alert-success">{successMessage}</div>}

          {/* CHOICE STEP - Select between Login and Register */}
          {step === "choice" && (
            <div className="auth-choice">
              <h2>Welcome to Zepto</h2>
              <p>Choose how you'd like to proceed</p>
              <button 
                className="btn-primary"
                onClick={() => setStep("register")}
              >
                Create New Account
              </button>
              <button 
                className="btn-secondary"
                onClick={() => setStep("login")}
              >
                Login to Existing Account
              </button>
            </div>
          )}

          {/* REGISTER STEP - Traditional registration form */}
          {step === "register" && (
            <form className="auth-form">
              <h2>Create Account</h2>
              
              <div className="form-section">
                <h3>Personal Information</h3>
                
                <input
                  type="email"
                  name="email"
                  placeholder="Email *"
                  value={registerData.email}
                  onChange={handleRegisterChange}
                  required
                />
                
                <input
                  type="text"
                  name="username"
                  placeholder="Username *"
                  value={registerData.username}
                  onChange={handleRegisterChange}
                  required
                />

                <input
                  type="text"
                  name="first_name"
                  placeholder="First Name"
                  value={registerData.first_name}
                  onChange={handleRegisterChange}
                />

                <input
                  type="text"
                  name="last_name"
                  placeholder="Last Name"
                  value={registerData.last_name}
                  onChange={handleRegisterChange}
                />

                <input
                  type="tel"
                  name="phone"
                  placeholder="Phone Number"
                  value={registerData.phone}
                  onChange={handleRegisterChange}
                />
              </div>

              <div className="form-section">
                <h3>Address</h3>
                
                <input
                  type="text"
                  name="address_line1"
                  placeholder="Address Line 1"
                  value={registerData.address_line1}
                  onChange={handleRegisterChange}
                />

                <input
                  type="text"
                  name="address_line2"
                  placeholder="Address Line 2"
                  value={registerData.address_line2}
                  onChange={handleRegisterChange}
                />

                <input
                  type="text"
                  name="city"
                  placeholder="City"
                  value={registerData.city}
                  onChange={handleRegisterChange}
                />

                <input
                  type="text"
                  name="state"
                  placeholder="State"
                  value={registerData.state}
                  onChange={handleRegisterChange}
                />

                <input
                  type="text"
                  name="zip_code"
                  placeholder="ZIP Code"
                  value={registerData.zip_code}
                  onChange={handleRegisterChange}
                />

                <input
                  type="text"
                  name="country"
                  placeholder="Country"
                  value={registerData.country}
                  onChange={handleRegisterChange}
                />
              </div>

              <div className="form-section">
                <h3>Password</h3>
                
                <input
                  type="password"
                  name="password"
                  placeholder="Password *"
                  value={registerData.password}
                  onChange={handleRegisterChange}
                  required
                />

                <input
                  type="password"
                  name="password2"
                  placeholder="Confirm Password *"
                  value={registerData.password2}
                  onChange={handleRegisterChange}
                  required
                />
              </div>

              <button 
                type="button"
                className="btn-primary"
                onClick={handleSendOtpRegister}
                disabled={isLoading}
              >
                {isLoading ? "Sending OTP..." : "Send OTP to Email"}
              </button>

              <p className="toggle-text">
                Already have an account?{" "}
                <span onClick={() => setStep("choice")} className="toggle-link">
                  Back
                </span>
              </p>
            </form>
          )}

          {/* OTP REGISTER STEP - Verify OTP for registration */}
          {step === "otp_register" && (
            <form className="auth-form">
              <h2>Verify Email</h2>
              <p className="otp-email">OTP sent to {otpData.email}</p>

              <input
                type="text"
                name="otp_code"
                placeholder="Enter 6-digit OTP"
                value={otpData.otp_code}
                onChange={handleOtpChange}
                maxLength="6"
                className="otp-input"
              />

              <div className="otp-timer">
                {otpTimer > 0 ? (
                  <p>OTP expires in {Math.floor(otpTimer / 60)}:{(otpTimer % 60).toString().padStart(2, '0')}</p>
                ) : (
                  <p className="expired">OTP expired</p>
                )}
              </div>

              <button 
                type="button"
                className="btn-primary"
                onClick={handleVerifyOtpRegister}
                disabled={isLoading || otpData.otp_code.length !== 6}
              >
                {isLoading ? "Verifying..." : "Verify OTP & Register"}
              </button>

              <p className="toggle-text">
                <span onClick={() => handleSendOtpRegister()} className="toggle-link">
                  Resend OTP
                </span>
                {" | "}
                <span onClick={() => setStep("register")} className="toggle-link">
                  Back
                </span>
              </p>
            </form>
          )}

          {/* LOGIN STEP - Login method selection */}
          {step === "login" && (
            <div className="auth-form">
              <h2>Login</h2>
              <p>Choose login method</p>

              <div className="login-methods">
                <button 
                  type="button"
                  className="btn-primary"
                  onClick={() => setStep("otp_login")}
                >
                  Login with OTP
                </button>
                
                <div className="divider">OR</div>
                
                <form onSubmit={handleTraditionalLogin}>
                  <input
                    type="email"
                    name="email"
                    placeholder="Email"
                    value={loginData.email}
                    onChange={handleLoginChange}
                    required
                  />

                  <input
                    type="password"
                    name="password"
                    placeholder="Password"
                    value={loginData.password}
                    onChange={handleLoginChange}
                    required
                  />

                  <button 
                    type="submit"
                    className="btn-secondary"
                    disabled={isLoading}
                  >
                    {isLoading ? "Logging in..." : "Login with Password"}
                  </button>
                </form>
              </div>

              <p className="toggle-text">
                Don't have an account?{" "}
                <span onClick={() => setStep("choice")} className="toggle-link">
                  Back
                </span>
              </p>
            </div>
          )}

          {/* OTP LOGIN STEP - Login with OTP */}
          {step === "otp_login" && (
            <form className="auth-form">
              <h2>Login with OTP</h2>

              {!otpSent ? (
                <>
                  <input
                    type="email"
                    name="email"
                    placeholder="Enter your email"
                    value={otpData.email}
                    onChange={handleOtpChange}
                    required
                  />

                  <button 
                    type="button"
                    className="btn-primary"
                    onClick={handleSendOtpLogin}
                    disabled={isLoading || !otpData.email}
                  >
                    {isLoading ? "Sending..." : "Send OTP"}
                  </button>
                </>
              ) : (
                <>
                  <p className="otp-email">OTP sent to {otpData.email}</p>

                  <input
                    type="text"
                    name="otp_code"
                    placeholder="Enter 6-digit OTP"
                    value={otpData.otp_code}
                    onChange={handleOtpChange}
                    maxLength="6"
                    className="otp-input"
                  />

                  <div className="otp-timer">
                    {otpTimer > 0 ? (
                      <p>OTP expires in {Math.floor(otpTimer / 60)}:{(otpTimer % 60).toString().padStart(2, '0')}</p>
                    ) : (
                      <p className="expired">OTP expired</p>
                    )}
                  </div>

                  <button 
                    type="button"
                    className="btn-primary"
                    onClick={handleLoginWithOtp}
                    disabled={isLoading || otpData.otp_code.length !== 6}
                  >
                    {isLoading ? "Logging in..." : "Login"}
                  </button>

                  <p className="toggle-text">
                    <span 
                      onClick={() => {
                        setOtpData({ ...otpData, otp_code: "" });
                        setOtpSent(false);
                      }} 
                      className="toggle-link"
                    >
                      Change Email
                    </span>
                  </p>
                </>
              )}

              <p className="toggle-text">
                <span onClick={() => setStep("login")} className="toggle-link">
                  Back
                </span>
              </p>
            </form>
          )}

          <div className="footer">
            <p>© 2024 Zepto. All rights reserved.</p>
          </div>
        </div>
      </div>
    </div>
  );
}
