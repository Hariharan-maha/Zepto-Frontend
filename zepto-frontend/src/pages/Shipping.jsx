import { useState, useContext } from "react";
import { useNavigate } from "react-router-dom";
import { CartContext } from "../context/CartContext";
import "./Shipping.css";

export default function Shipping() {
  const navigate = useNavigate();
  const { cart, getTotalPrice, clearCart } = useContext(CartContext);
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    email: "",
    phone: "",
    firstName: "",
    lastName: "",
    address: "",
    city: "",
    state: "",
    pincode: "",
    cardNumber: "",
    expiryDate: "",
    cvv: ""
  });

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handlePlaceOrder = () => {
    if (step === 3) {
      alert(`Order placed successfully! Order ID: ${Math.floor(Math.random() * 1000000)}`);
      clearCart();
      navigate("/");
    } else {
      setStep(step + 1);
    }
  };

  if (cart.length === 0) {
    return (
      <div className="shipping-page">
        <div className="empty-cart">
          <h2>No items in cart</h2>
          <button onClick={() => navigate("/")} className="continue-btn">
            Back to Shopping
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="shipping-page">
      <div className="shipping-container">
        <button onClick={() => navigate("/cart")} className="back-btn">
          ← Back
        </button>

        {/* Progress Steps */}
        <div className="progress-steps">
          <div className={`step ${step >= 1 ? "active" : ""}`}>
            <div className="step-number">1</div>
            <span>Delivery</span>
          </div>
          <div className={`step-line ${step >= 2 ? "active" : ""}`}></div>
          <div className={`step ${step >= 2 ? "active" : ""}`}>
            <div className="step-number">2</div>
            <span>Address</span>
          </div>
          <div className={`step-line ${step >= 3 ? "active" : ""}`}></div>
          <div className={`step ${step >= 3 ? "active" : ""}`}>
            <div className="step-number">3</div>
            <span>Payment</span>
          </div>
        </div>

        <div className="shipping-content">
          <div className="form-section">
            {step === 1 && (
              <div className="step-form">
                <h2>Delivery Information</h2>
                <div className="form-group">
                  <label>Email Address</label>
                  <input
                    type="email"
                    name="email"
                    value={formData.email}
                    onChange={handleInputChange}
                    placeholder="your@email.com"
                  />
                </div>
                <div className="form-group">
                  <label>Phone Number</label>
                  <input
                    type="tel"
                    name="phone"
                    value={formData.phone}
                    onChange={handleInputChange}
                    placeholder="+91 9999999999"
                  />
                </div>
                <div className="delivery-options">
                  <h3>Delivery Type</h3>
                  <label className="radio-option">
                    <input type="radio" defaultChecked={true} />
                    <span>Express - 10-15 minutes (₹0)</span>
                  </label>
                  <label className="radio-option">
                    <input type="radio" />
                    <span>Standard - 30-45 minutes (₹0)</span>
                  </label>
                </div>
              </div>
            )}

            {step === 2 && (
              <div className="step-form">
                <h2>Delivery Address</h2>
                <div className="form-row">
                  <div className="form-group">
                    <label>First Name</label>
                    <input
                      type="text"
                      name="firstName"
                      value={formData.firstName}
                      onChange={handleInputChange}
                      placeholder="First Name"
                    />
                  </div>
                  <div className="form-group">
                    <label>Last Name</label>
                    <input
                      type="text"
                      name="lastName"
                      value={formData.lastName}
                      onChange={handleInputChange}
                      placeholder="Last Name"
                    />
                  </div>
                </div>
                <div className="form-group">
                  <label>Address</label>
                  <input
                    type="text"
                    name="address"
                    value={formData.address}
                    onChange={handleInputChange}
                    placeholder="House No., Building Name"
                  />
                </div>
                <div className="form-row">
                  <div className="form-group">
                    <label>City</label>
                    <input
                      type="text"
                      name="city"
                      value={formData.city}
                      onChange={handleInputChange}
                      placeholder="City"
                    />
                  </div>
                  <div className="form-group">
                    <label>State</label>
                    <input
                      type="text"
                      name="state"
                      value={formData.state}
                      onChange={handleInputChange}
                      placeholder="State"
                    />
                  </div>
                  <div className="form-group">
                    <label>Pincode</label>
                    <input
                      type="text"
                      name="pincode"
                      value={formData.pincode}
                      onChange={handleInputChange}
                      placeholder="400000"
                    />
                  </div>
                </div>
              </div>
            )}

            {step === 3 && (
              <div className="step-form">
                <h2>Payment Method</h2>
                <div className="payment-options">
                  <label className="radio-option">
                    <input type="radio" defaultChecked={true} />
                    <span>💳 Credit/Debit Card</span>
                  </label>
                  <label className="radio-option">
                    <input type="radio" />
                    <span>📱 UPI</span>
                  </label>
                  <label className="radio-option">
                    <input type="radio" />
                    <span>💰 Cash on Delivery</span>
                  </label>
                </div>

                <div className="form-group">
                  <label>Card Number</label>
                  <input
                    type="text"
                    name="cardNumber"
                    value={formData.cardNumber}
                    onChange={handleInputChange}
                    placeholder="1234 5678 9012 3456"
                  />
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label>Expiry Date</label>
                    <input
                      type="text"
                      name="expiryDate"
                      value={formData.expiryDate}
                      onChange={handleInputChange}
                      placeholder="MM/YY"
                    />
                  </div>
                  <div className="form-group">
                    <label>CVV</label>
                    <input
                      type="text"
                      name="cvv"
                      value={formData.cvv}
                      onChange={handleInputChange}
                      placeholder="123"
                    />
                  </div>
                </div>
              </div>
            )}

            <button onClick={handlePlaceOrder} className="next-btn">
              {step === 3 ? "Place Order" : "Next"}
            </button>
          </div>

          {/* Order Summary Sidebar */}
          <div className="order-summary">
            <h3>Order Summary</h3>
            <div className="summary-items">
              {cart.map(item => (
                <div key={item.id} className="summary-item">
                  <span>{item.name} x {item.quantity}</span>
                  <span>₹{item.price * item.quantity}</span>
                </div>
              ))}
            </div>
            <div className="summary-total">
              <span>Total</span>
              <span>₹{getTotalPrice()}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
