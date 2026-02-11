import { useState, useContext } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { CartContext } from "../context/CartContext";
import products from "../data/products";
import "./ProductDetail.css";

export default function ProductDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { addToCart } = useContext(CartContext);
  const [quantity, setQuantity] = useState(1);

  const product = products.find(p => p.id === parseInt(id));

  if (!product) {
    return (
      <div className="product-detail">
        <div className="not-found">
          <h2>Product not found</h2>
          <button onClick={() => navigate("/")} className="back-btn">
            Back to Products
          </button>
        </div>
      </div>
    );
  }

  const handleAddToCart = () => {
    addToCart(product, quantity);
    alert(`${quantity} item(s) added to cart!`);
  };

  const relatedProducts = products
    .filter(p => p.category === product.category && p.id !== product.id)
    .slice(0, 4);

  return (
    <div className="product-detail">
      <div className="detail-container">
        <button onClick={() => navigate("/")} className="back-btn">
          ← Back
        </button>

        <div className="detail-content">
          <div className="detail-image">
            <img src={product.image} alt={product.name} />
            {product.discount && (
              <div className="discount-badge-large">{product.discount}% OFF</div>
            )}
          </div>

          <div className="detail-info">
            <h1>{product.name}</h1>
            <p className="category-badge">{product.category}</p>
            
            <div className="rating-section">
              <span className="rating-stars">⭐ {product.rating}</span>
              <span className="review-count">312 Reviews</span>
            </div>

            <div className="price-section-detail">
              <span className="price-detail">₹{product.price}</span>
              {product.originalPrice && (
                <>
                  <span className="original-price-detail">₹{product.originalPrice}</span>
                  <span className="savings">Save ₹{product.originalPrice - product.price}</span>
                </>
              )}
            </div>

            <div className="description">
              <h3>Product Details</h3>
              <ul>
                <li>✓ Fresh and natural produce</li>
                <li>✓ Sourced directly from farms</li>
                <li>✓ Quality assured</li>
                <li>✓ Delivered fresh to your door</li>
              </ul>
            </div>

            <div className="quantity-section">
              <label>Quantity:</label>
              <div className="quantity-control">
                <button 
                  className="qty-btn"
                  onClick={() => setQuantity(Math.max(1, quantity - 1))}
                >
                  −
                </button>
                <input 
                  type="number" 
                  value={quantity}
                  onChange={(e) => setQuantity(Math.max(1, parseInt(e.target.value) || 1))}
                  className="qty-input"
                />
                <button 
                  className="qty-btn"
                  onClick={() => setQuantity(quantity + 1)}
                >
                  +
                </button>
              </div>
            </div>

            <button onClick={handleAddToCart} className="add-to-cart-btn">
              Add to Cart
            </button>
          </div>
        </div>

        {relatedProducts.length > 0 && (
          <div className="related-products">
            <h2>Related Products</h2>
            <div className="related-grid">
              {relatedProducts.map(p => (
                <div 
                  key={p.id}
                  className="related-card"
                  onClick={() => navigate(`/product/${p.id}`)}
                >
                  <img src={p.image} alt={p.name} />
                  <h4>{p.name}</h4>
                  <p>₹{p.price}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
