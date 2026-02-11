import { useState } from "react";
import { useNavigate } from "react-router-dom";
import ProductCard from "../components/ProductCard";
import products from "../data/products";
import "./Home.css";

export default function Home() {
  const navigate = useNavigate();
  const [selectedCategory, setSelectedCategory] = useState("All");

  const categories = ["All", "Fruits", "Vegetables", "Dairy", "Bakery", "Beverages"];
  
  const filteredProducts = selectedCategory === "All" 
    ? products 
    : products.filter(p => p.category === selectedCategory);

  const handleProductClick = (product) => {
    navigate(`/product/${product.id}`);
  };

  return (
    <div className="home">
      <div className="banner">
        <div className="banner-content">
          <h1>Fresh Groceries in 10 Minutes</h1>
          <p>Order now and get instant delivery to your doorstep</p>
          <button className="cta-btn">Start Shopping</button>
        </div>
        <div className="banner-illustration">
          <div className="floating-item">🥬</div>
          <div className="floating-item delay-1">🍎</div>
          <div className="floating-item delay-2">🥕</div>
        </div>
      </div>

      <div className="container">
        <div className="categories">
          {categories.map(cat => (
            <button
              key={cat}
              className={`category-btn ${selectedCategory === cat ? "active" : ""}`}
              onClick={() => setSelectedCategory(cat)}
            >
              {cat}
            </button>
          ))}
        </div>

        <div className="products-grid">
          {filteredProducts.length > 0 ? (
            filteredProducts.map(product => (
              <ProductCard 
                key={product.id} 
                product={product}
                onProductClick={handleProductClick}
              />
            ))
          ) : (
            <div className="no-products">
              <p>No products found in this category</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
