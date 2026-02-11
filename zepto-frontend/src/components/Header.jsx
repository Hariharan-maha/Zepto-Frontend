import { useContext } from "react";
import { useNavigate } from "react-router-dom";
import { CartContext } from "../context/CartContext";
import "./Header.css";

export default function Header() {
  const { getTotalItems } = useContext(CartContext);
  const navigate = useNavigate();

  return (
    <header className="header">
      <div className="header-container">
        <div className="header-left">
          <div className="logo" onClick={() => navigate("/")}>
            <span className="logo-icon">🛒</span>
            <span className="logo-text">Zepto</span>
          </div>
        </div>
        <div className="header-center">
          <input 
            type="text" 
            placeholder="Search groceries..." 
            className="search-box"
          />
        </div>
        <div className="header-right">
          <button className="cart-btn" onClick={() => navigate("/cart")}>
            <span>🛒</span>
            <span className="cart-badge">{getTotalItems()}</span>
          </button>
          <button className="profile-btn" onClick={() => navigate("/login")}>👤</button>
        </div>
      </div>
    </header>
  );
}
