import { useContext } from "react";
import { CartContext } from "../context/CartContext";
import "./ProductCard.css";

export default function ProductCard({ product, onProductClick }) {
  const { addToCart } = useContext(CartContext);

  const handleAddToCart = (e) => {
    e.stopPropagation();
    addToCart(product, 1);
  };

  return (
    <div 
      className="product-card"
      onClick={() => onProductClick(product)}
    >
      <div className="card-image-container">
        <img src={product.image} alt={product.name} className="card-image" />
        <div className="card-overlay">
          <button className="add-btn" onClick={handleAddToCart}>Add to Cart</button>
        </div>
        {product.discount && (
          <div className="discount-badge">{product.discount}% OFF</div>
        )}
      </div>
      <div className="card-content">
        <h3 className="card-name">{product.name}</h3>
        <p className="card-category">{product.category}</p>
        <div className="card-footer">
          <div className="price-section">
            <span className="price">₹{product.price}</span>
            {product.originalPrice && (
              <span className="original-price">₹{product.originalPrice}</span>
            )}
          </div>
          <span className="rating">⭐ {product.rating}</span>
        </div>
      </div>
    </div>
  );
}
