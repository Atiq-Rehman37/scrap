import { Link, useNavigate } from "react-router-dom";
import { FaSearch } from "react-icons/fa";
import { useState } from "react";

import { useProducts } from "../context/ProductContext";

function Navbar() {
  const [query, setQuery] = useState("");

  const navigate = useNavigate();

  const { searchProducts } = useProducts();

  const handleSearch = async (e) => {
    e.preventDefault();

    const searchQuery = query.trim();

    if (!searchQuery) return;

    // Clear search input
    setQuery("");

    // Go to products page
    navigate("/products");

    // Call backend
    await searchProducts(searchQuery);
  };

  return (
    <nav className="navbar navbar-expand-lg border-bottom sticky-top shadow-sm">
      <div className="container py-2">
        {/* Logo */}
        <Link
          to="/"
          className="navbar-brand fw-bold fs-4 d-flex align-items-center justify-content-center"
        >
          <img
            src="favicon.png"
            alt="PriceWise logo displayed in the navigation bar"
            height={40}
            width={40}
          />
          Price
          <span className="text-primary">Wise</span>
        </Link>

        {/* Mobile Toggle */}
        <button
          className="navbar-toggler"
          type="button"
          data-bs-toggle="collapse"
          data-bs-target="#navbarContent"
          aria-controls="navbarContent"
          aria-expanded="false"
          aria-label="Toggle navigation"
        >
          <span className="navbar-toggler-icon"></span>
        </button>

        {/* Navbar Content */}
        <div className="collapse navbar-collapse" id="navbarContent">
          {/* Search */}
          <form
            className="navbar-search mx-lg-4 my-3 my-lg-0 flex-grow-1"
            onSubmit={handleSearch}
          >
            <div className="input-group">
              <span className="input-group-text">
                <FaSearch />
              </span>

              <input
                type="text"
                className="form-control"
                placeholder="Search products..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />

              <button className="btn btn-primary px-4 text-white" type="submit">
                Search
              </button>
            </div>
          </form>

          {/* Navigation Links */}
          <div className="navbar-nav ms-lg-auto align-items-lg-center gap-3">
            <Link to="/" className="nav-link">
              Home
            </Link>

            <Link to="/products" className="nav-link">
              Products
            </Link>

            <button className="btn btn-primary px-3 text-white" type="submit">
              Register
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
