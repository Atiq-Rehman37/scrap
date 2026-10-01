import { FaGithub, FaLinkedin, FaArrowRight } from "react-icons/fa";
import { Link } from "react-router-dom";

function Footer() {
  return (
    <footer className="pricewise-footer">
      <div className="container py-3">
        <div className="row g-5">
          {/* Brand */}
          <div className="col-lg-5">
            <Link to="/" className="footer-brand text-decoration-none">
              <img
                src="favicon.png"
                alt="PriceWise Logo"
                className="footer-logo"
                height={40}
                width={40}
              />
              Price<span>Wise</span>
            </Link>

            <p className="footer-description mt-3 mb-0">
              An intelligent product comparison platform that helps users
              compare products, prices and sellers across multiple online
              stores.
            </p>

            <div className="footer-brand-line mt-4"></div>
          </div>

          {/* Navigation */}
          <div className="col-6 col-lg-3">
            <h6 className="footer-heading mb-3">Platform</h6>

            <ul className="list-unstyled footer-links">
              <li className="mb-2">
                <Link to="/">Home</Link>
              </li>

              <li className="mb-2">
                <Link to="/products">Products</Link>
              </li>
            </ul>
          </div>

          {/* Features */}
          <div className="col-6 col-lg-4">
            <h6 className="footer-heading mb-3">Explore</h6>

            <div className="d-flex flex-column gap-2 footer-features">
              <span>Product Comparison</span>

              <span>Smart Recommendations</span>

              <span>Multi-Store Search</span>
            </div>
          </div>
        </div>

        {/* Bottom */}
        <div className="footer-divider"></div>

        <div className="d-flex flex-column flex-md-row justify-content-between align-items-center gap-4">
          <small className="footer-copyright">
            © {new Date().getFullYear()} PriceWise. All rights reserved.
          </small>

          <div className="d-flex align-items-center gap-3">
            {/* GitHub */}
            <a href="#" className="footer-social" aria-label="GitHub">
              <FaGithub />
            </a>

            {/* LinkedIn */}
            <a href="#" className="footer-social" aria-label="LinkedIn">
              <FaLinkedin />
            </a>

            {/* CTA */}
            <Link to="/products" className="footer-cta text-decoration-none">
              Start Comparing
              <FaArrowRight className="ms-2" />
            </Link>
          </div>
        </div>
      </div>
    </footer>
  );
}

export default Footer;
