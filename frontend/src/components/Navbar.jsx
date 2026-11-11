import { Link } from "react-router-dom";
import { FaArrowRight } from "react-icons/fa";

function Navbar() {
  return (
    <nav className="navbar navbar-expand-lg pricewise-navbar sticky-top">
      <div className="container py-2">
        {/* Brand */}
        <Link to="/" className="navbar-brand d-flex align-items-center gap-2">
          <img src="/favicon.png" alt="PriceWise" width="34" height="34" />

          <span>
            Price<span className="brand-highlight">Wise</span>
          </span>
        </Link>

        {/* Mobile Toggle */}
        <button
          className="navbar-toggler shadow-none"
          type="button"
          data-bs-toggle="collapse"
          data-bs-target="#pricewiseNavbar"
          aria-controls="pricewiseNavbar"
          aria-expanded="false"
          aria-label="Toggle navigation"
        >
          <span className="navbar-toggler-icon"></span>
        </button>

        {/* Navigation */}
        <div className="collapse navbar-collapse" id="pricewiseNavbar">
          <div className="navbar-nav ms-auto align-items-lg-center gap-lg-2">
            <Link to="/#how-it-works" className="nav-link">
              How it works
            </Link>

            <Link to="/#categories" className="nav-link">
              Explore
            </Link>

            <Link to="/products" className="nav-link">
              Compare prices
            </Link>

            <Link
              to="/login"
              className="btn btn-outline-secondary navbar-signin"
            >
              Sign in
            </Link>

            <Link to="/register" className="btn btn-success navbar-register">
              Create account <FaArrowRight className="ms-1" size={11} />
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
