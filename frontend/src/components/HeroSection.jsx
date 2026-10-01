import {
  FaLaptop,
  FaCheck,
  FaStar,
  FaArrowAltCircleRight,
  FaArrowRight,
} from "react-icons/fa";

function HeroSection() {
  return (
    <section className="hero-section">
      <div className="container py-2">
        <div className="row align-items-center g-5">
          {/* Left Content */}
          <div className="col-lg-7">
            <span className="hero-badge">SMART PRODUCT COMPARISON</span>

            <h1 className="hero-title display-3 fw-bold mt-3 mb-4">
              Find the Right Product.
              <br />
              <span>Make the Smarter Choice.</span>
            </h1>

            <p className="hero-description lead mb-4">
              Compare products, prices, ratings and sellers from multiple stores
              — and discover the product that offers the best overall value.
            </p>

            <button className="btn btn-primary px-4 py-2 fw-semibold rounded shadow text-white">
              View Products
              <FaArrowRight className="ms-2" size={14} />
            </button>
          </div>

          {/* Right Visual */}
          <div className="col-lg-5">
            <div className="comparison-preview">
              {/* Preview Header */}
              <div className="preview-header">
                <span>Smart Comparison</span>

                <span className="preview-status">● Live</span>
              </div>

              {/* Product */}
              <div className="preview-product">
                <div className="preview-image">
                  <FaLaptop />
                </div>

                <div className="flex-grow-1">
                  <h6 className="mb-1">Gaming Laptop</h6>

                  <small className="text-secondary">3 stores compared</small>
                </div>
              </div>

              {/* Store Comparison */}

              <div className="store-row">
                <span>Amazon</span>

                <strong>$899</strong>

                <span className="rating">
                  <FaStar /> 4.6
                </span>
              </div>

              <div className="store-row">
                <span>Daraz</span>

                <strong>$929</strong>

                <span className="rating">
                  <FaStar /> 4.8
                </span>
              </div>

              <div className="store-row recommended">
                <div>
                  <span>PriceOye</span>

                  <small className="recommend-label">Best Value</small>
                </div>

                <strong>$879</strong>

                <span className="rating">
                  <FaStar /> 4.7
                </span>
              </div>

              {/* Recommendation */}
              <div className="recommendation-box">
                <div className="recommend-icon">
                  <FaCheck />
                </div>

                <div>
                  <small>Smart Recommendation</small>

                  <p className="mb-0">
                    Best overall value based on price, rating and seller data.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export default HeroSection;
