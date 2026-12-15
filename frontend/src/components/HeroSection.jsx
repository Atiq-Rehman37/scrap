import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  FaSearch,
  FaArrowRight,
  FaCheckCircle,
  FaTag,
  FaShieldAlt,
} from "react-icons/fa";

import { useProducts } from "../context/ProductContext";

function HeroSection() {
  const [query, setQuery] = useState("");

  const navigate = useNavigate();
  const { searchProducts, category, setCategory } = useProducts();

  const handleSearch = async (e) => {
    e.preventDefault();

    const searchQuery = query.trim();

    if (!searchQuery) return;

    setQuery("");
    navigate("/products");

    await searchProducts(searchQuery, category);
  };

  return (
    <>
      {/* HERO */}
      <section className="pricewise-hero">
        <div className="container">
          <div className="row align-items-center g-4 g-lg-5">
            {/* LEFT CONTENT */}
            <div className="col-lg-7">
              <div className="hero-eyebrow mb-3">
                <span className="hero-eyebrow-dot"></span>A SMARTER WAY TO SHOP
                IN PAKISTAN
              </div>

              <h1 className="pricewise-hero-title mb-3">
                Find the right product.
                <span> Make the smarter choice.</span>
              </h1>

              <p className="pricewise-hero-description mb-4">
                Search once. See trusted local stores side by side, then
                understand which offer is actually worth your money.
              </p>

              {/* SEARCH FORM */}
              <form
                className="pricewise-hero-search mb-3"
                onSubmit={handleSearch}
              >
                <div className="input-group align-items-center">
                  <span className="input-group-text">
                    <FaSearch />
                  </span>

                  <select
                    className="form-select category-select"
                    value={category}
                    onChange={(e) => setCategory(e.target.value)}
                    aria-label="Select product category"
                    style={{ maxWidth: "145px" }}
                  >
                    <option value="electronics">Electronics</option>
                    <option value="clothing">Clothing</option>
                  </select>

                  <input
                    type="search"
                    className="form-control"
                    placeholder='Try "Samsung Galaxy A55" or "Nike Hoodie"'
                    value={query}
                    required
                    onChange={(e) => setQuery(e.target.value)}
                    aria-label="Search products"
                  />

                  <button className="btn hero-search-button" type="submit">
                    Compare prices
                    <FaArrowRight className="ms-2" size={12} />
                  </button>
                </div>
              </form>

              <div className="hero-trust-note">
                <FaShieldAlt />
                <span>
                  Offers from stores shoppers in Pakistan know and trust
                </span>
              </div>
            </div>

            {/* RIGHT IMAGE */}
            <div className="col-lg-5">
              <div className="hero-visual">
                <img
                  src="herobg.jpg"
                  alt="Headphones, smartphone and laptop"
                  className="hero-main-image"
                />

                {/* BEST VALUE CARD */}
                <div className="hero-floating-card hero-value-card">
                  <div className="d-flex justify-content-between align-items-center mb-2">
                    <small className="fw-semibold">BEST VALUE</small>
                    <FaTag className="hero-card-icon" />
                  </div>

                  <small className="text-secondary">Wireless headphones</small>

                  <h5 className="fw-bold mb-2">PKR 31,499</h5>

                  <span className="hero-saving-badge">Save PKR 4,500</span>
                </div>

                {/* VALUE MESSAGE */}
                <div className="hero-floating-card hero-confidence-card">
                  <div className="hero-confidence-icon">
                    <FaCheckCircle />
                  </div>

                  <div>
                    <h6 className="mb-1">More than the lowest price</h6>
                    <p className="mb-0">Value, availability and seller trust</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}

export default HeroSection;
