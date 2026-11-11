import React from "react";
import { FaGithub, FaLinkedin, FaArrowRight, FaSearch } from "react-icons/fa";
import { Link } from "react-router-dom";

function Footer() {
  return (
    <footer className="pricewise-footer">
      <div className="container">
        {/* Main Footer */}
        <div className="row g-5 footer-main">
          {/* Brand */}
          <div className="col-lg-5 col-md-12">
            <Link to="/" className="footer-brand text-decoration-none">
              <img
                src="/favicon.png"
                alt="PriceWise Logo"
                className="footer-logo"
                height={42}
                width={42}
              />

              <span>
                Price<span className="footer-brand-highlight">Wise</span>
              </span>
            </Link>

            <p className="footer-description mt-4">
              An intelligent product comparison platform that helps you compare
              products, prices, and sellers across multiple online stores.
            </p>

            <div className="footer-brand-tagline mt-4">
              <FaSearch />
              <span>Compare smarter. Shop better.</span>
            </div>
          </div>

          {/* Platform */}
          <div className="col-6 col-md-4 col-lg-2">
            <h6 className="footer-heading">Platform</h6>

            <ul className="list-unstyled footer-links">
              <li>
                <Link to="/">Home</Link>
              </li>

              <li>
                <Link to="/products">Products</Link>
              </li>

              <li>
                <Link to="/#categories">Categories</Link>
              </li>

              <li>
                <Link to="/#how-it-works">How It Works</Link>
              </li>
            </ul>
          </div>

          {/* Explore */}
          <div className="col-6 col-md-4 col-lg-2">
            <h6 className="footer-heading">Explore</h6>

            <ul className="list-unstyled footer-links">
              <li>
                <Link to="/products">Compare Prices</Link>
              </li>

              <li>
                <Link to="/#recommendations">Smart Recommendations</Link>
              </li>

              <li>
                <Link to="/products">Multi-Store Search</Link>
              </li>
            </ul>
          </div>

          {/* Get Started */}
          <div className="col-md-4 col-lg-3">
            <h6 className="footer-heading">Get Started</h6>

            <p className="footer-get-started-text">
              Find the right product by comparing your options.
            </p>

            <Link to="/products" className="footer-cta text-decoration-none">
              Start Comparing
              <FaArrowRight />
            </Link>
          </div>
        </div>

        {/* Divider */}
        <div className="footer-divider"></div>

        {/* Bottom Footer */}
        <div className="footer-bottom d-flex flex-column flex-md-row justify-content-between align-items-center gap-3">
          <small className="footer-copyright">
            © {new Date().getFullYear()} PriceWise. All rights reserved.
          </small>

          <div className="d-flex align-items-center gap-3">
            <span className="footer-follow-text">Connect with us</span>

            <a
              href="https://github.com/Atiq-Rehman37"
              target="_blank"
              rel="noreferrer"
              className="footer-social"
              aria-label="GitHub"
            >
              <FaGithub />
            </a>

            <a
              href="https://www.linkedin.com/"
              target="_blank"
              rel="noreferrer"
              className="footer-social"
              aria-label="LinkedIn"
            >
              <FaLinkedin />
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
}

export default Footer;
