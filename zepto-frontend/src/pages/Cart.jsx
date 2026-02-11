import { useContext } from "react";
import { useNavigate } from "react-router-dom";
import { CartContext } from "../context/CartContext";
import "./Cart.css";

export default function Cart() {
  const navigate = useNavigate();
  const { cart, removeFromCart, updateQuantity, getTotalPrice, clearCart } = useContext(CartContext);

  if (cart.length === 0) {
    return (
      <div className="cart-page">
        <div className="empty-cart">
          <div className="empty-icon">🛒</div>
          <h2>Your cart is empty</h2>
          <p>Add some fresh groceries to your cart</p>
          <button onClick={() => navigate("/")} className="continue-btn">
            Continue Shopping
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="cart-page">
      <div className="cart-container">
        <button onClick={() => navigate("/")} className="back-btn">
          ← Back
        </button>

        <h1>Shopping Cart</h1>

        <div className="cart-content">
          <div className="cart-items">
            {cart.map(item => (
              <div key={item.id} className="cart-item">
                <img src={item.image} alt={item.name} className="item-image" />
                
                <div className="item-details">
                  <h3>{item.name}</h3>
                  <p className="item-category">{item.category}</p>
                  <p className="item-price">₹{item.price} per unit</p>
                </div>

                <div className="item-quantity">
                  <button 
                    onClick={() => updateQuantity(item.id, item.quantity - 1)}
                    className="qty-btn"
                  >
                    −
                  </button>
                  <span>{item.quantity}</span>
                  <button 
                    onClick={() => updateQuantity(item.id, item.quantity + 1)}
                    className="qty-btn"
                  >
                    +
                  </button>
                </div>

                <div className="item-total">
                  <p className="total-price">₹{item.price * item.quantity}</p>
                </div>

                <button 
                  onClick={() => removeFromCart(item.id)}
                  className="remove-btn"
                >
                  Remove
                </button>
              </div>
            ))}
          </div>

          <div className="cart-summary">
            <h2>Order Summary</h2>
            
            <div className="summary-row">
              <span>Subtotal ({cart.length} items)</span>
              <span>₹{getTotalPrice()}</span>
            </div>

            <div className="summary-row">
              <span>Delivery Fee</span>
              <span className="free">FREE</span>
            </div>

            <div className="summary-row discount">
              <span>Discount</span>
              <span>−₹{calculateDiscount()}</span>
            </div>

            <div className="summary-divider"></div>

            <div className="summary-row total">
              <span>Total Amount</span>
              <span>₹{getTotalPrice()}</span>
            </div>

            <button 
              onClick={() => navigate("/shipping")}
              className="checkout-btn"
            >
              Proceed to Checkout
            </button>

            <button 
              onClick={() => navigate("/")}
              className="continue-shopping"
            >
              Continue Shopping
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

function calculateDiscount() {
  return Math.floor(Math.random() * 100) + 50;
}
