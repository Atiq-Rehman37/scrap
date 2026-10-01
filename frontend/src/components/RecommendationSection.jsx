import {
  FaBrain,
  FaStar,
  FaMoneyBillWave,
  FaStore,
  FaChartLine,
  FaCheckCircle,
} from "react-icons/fa";

function RecommendationSection() {
  return (
    <section className="py-3 bg-light">
      <div className="container py-5">
        {/* Heading */}
        <div className="row justify-content-center text-center mb-5">
          <div className="col-lg-7">
            <span className="badge recommendation-badge px-3 py-2">
              SMART RECOMMENDATION
            </span>

            <h2 className="display-6 fw-bold mt-3 mb-3 recommendation-title">
              More Than Just the
              <span className="recommendation-highlight"> Lowest Price.</span>
            </h2>

            <p className="text-secondary mb-0">
              Our system considers different product and seller factors to help
              identify an option with strong overall value.
            </p>
          </div>
        </div>

        <div className="row g-4 align-items-stretch">
          {/* Left - Recommendation Result */}
          <div className="col-lg-5">
            <div className="card h-100 border-0 shadow-sm rounded-4 p-4 recommendation-card">
              <div className="d-flex justify-content-between align-items-start mb-4">
                <div>
                  <span className="text-secondary small">
                    RECOMMENDED PRODUCT
                  </span>

                  <h4 className="fw-bold mt-2 mb-0">Lenovo Gaming Laptop</h4>
                </div>

                <div className="recommendation-brain-icon rounded-3 p-3 fs-4">
                  <FaBrain />
                </div>
              </div>

              {/* Score */}
              <div className="recommendation-score rounded-4 p-4 mb-4">
                <div className="d-flex justify-content-between align-items-center">
                  <div>
                    <span className="text-secondary small">Overall Score</span>

                    <h2 className="fw-bold recommendation-score-value mb-0">
                      91%
                    </h2>
                  </div>

                  <FaCheckCircle className="text-success fs-2" />
                </div>
              </div>

              {/* Recommendation Summary */}
              <div className="d-flex gap-3">
                <div className="text-success fs-5">
                  <FaCheckCircle />
                </div>

                <div>
                  <h6 className="fw-bold mb-1">Strong overall value</h6>

                  <p className="text-secondary small mb-0">
                    Good balance between price, product rating, reviews and
                    seller information.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Right - Factors */}
          <div className="col-lg-7">
            <div className="card h-100 border-0 shadow-sm rounded-4 p-4 recommendation-card">
              <div className="mb-4">
                <span className="text-secondary small">DECISION FACTORS</span>

                <h4 className="fw-bold mt-2">What the system analyzes</h4>
              </div>

              <div className="row g-3">
                {/* Price */}
                <div className="col-md-6">
                  <div className="border rounded-4 p-3 h-100 recommendation-factor">
                    <div className="d-flex align-items-center gap-3">
                      <div className="bg-success-subtle text-success rounded-3 p-2">
                        <FaMoneyBillWave />
                      </div>

                      <div>
                        <h6 className="fw-bold mb-1">Price</h6>

                        <small className="text-secondary">
                          Competitive pricing
                        </small>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Rating */}
                <div className="col-md-6">
                  <div className="border rounded-4 p-3 h-100 recommendation-factor">
                    <div className="d-flex align-items-center gap-3">
                      <div className="bg-warning-subtle text-warning-emphasis rounded-3 p-2">
                        <FaStar />
                      </div>

                      <div>
                        <h6 className="fw-bold mb-1">Rating</h6>

                        <small className="text-secondary">
                          Product quality signal
                        </small>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Reviews */}
                <div className="col-md-6">
                  <div className="border rounded-4 p-3 h-100 recommendation-factor">
                    <div className="d-flex align-items-center gap-3">
                      <div className="recommendation-factor-icon rounded-3 p-2">
                        <FaChartLine />
                      </div>

                      <div>
                        <h6 className="fw-bold mb-1">Reviews</h6>

                        <small className="text-secondary">
                          Review volume and feedback
                        </small>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Seller */}
                <div className="col-md-6">
                  <div className="border rounded-4 p-3 h-100 recommendation-factor">
                    <div className="d-flex align-items-center gap-3">
                      <div className="recommendation-seller-icon rounded-3 p-2">
                        <FaStore />
                      </div>

                      <div>
                        <h6 className="fw-bold mb-1">Seller</h6>

                        <small className="text-secondary">
                          Seller information
                        </small>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Bottom Note */}
              <div className="recommendation-alert border-0 rounded-4 mt-4 mb-0">
                <div className="d-flex gap-2">
                  <FaBrain className="mt-1" />

                  <small>
                    The final recommendation can combine multiple factors
                    instead of relying on price alone.
                  </small>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export default RecommendationSection;
