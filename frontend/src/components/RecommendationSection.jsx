import React from "react";
import {
  FaBrain,
  FaStar,
  FaMoneyBillWave,
  FaStore,
  FaChartLine,
  FaCheckCircle,
} from "react-icons/fa";

function RecommendationSection() {
  const factors = [
    {
      title: "Price",
      description: "Competitive pricing",
      icon: <FaMoneyBillWave />,
      className: "price-factor",
    },
    {
      title: "Rating",
      description: "Product quality signal",
      icon: <FaStar />,
      className: "rating-factor",
    },
    {
      title: "Reviews",
      description: "Review volume and feedback",
      icon: <FaChartLine />,
      className: "reviews-factor",
    },
    {
      title: "Seller",
      description: "Seller information",
      icon: <FaStore />,
      className: "seller-factor",
    },
  ];

  return (
    <section className="pricewise-recommendation py-5" id="recommendations">
      <div className="container py-lg-4">
        {/* Section Heading */}
        <div className="row justify-content-center text-center mb-5">
          <div className="col-lg-7">
            <span className="recommendation-eyebrow">SMART RECOMMENDATION</span>

            <h2 className="recommendation-title mt-3 mb-3">
              More Than Just the
              <span> Lowest Price.</span>
            </h2>

            <p className="recommendation-subtitle mb-0">
              Our system considers different product and seller factors to help
              identify an option with strong overall value.
            </p>
          </div>
        </div>

        <div className="row g-4 align-items-stretch">
          {/* Recommendation Result */}
          <div className="col-lg-5">
            <div className="recommendation-result-card h-100">
              <div className="d-flex justify-content-between align-items-start mb-4">
                <div>
                  <span className="recommendation-card-label">
                    RECOMMENDED PRODUCT
                  </span>

                  <h4 className="recommendation-product-name mt-2 mb-0">
                    Lenovo Gaming Laptop
                  </h4>
                </div>

                <div className="recommendation-brain-icon">
                  <FaBrain />
                </div>
              </div>

              {/* Score */}
              <div className="recommendation-score-box mb-4">
                <div className="d-flex justify-content-between align-items-center">
                  <div>
                    <span className="recommendation-card-label">
                      OVERALL SCORE
                    </span>

                    <h2 className="recommendation-score-value mb-0 mt-2">
                      91%
                    </h2>
                  </div>

                  <FaCheckCircle className="recommendation-check-icon" />
                </div>

                <div className="recommendation-progress mt-3">
                  <div
                    className="recommendation-progress-bar"
                    style={{ width: "91%" }}
                  />
                </div>

                <small className="recommendation-score-caption">
                  Sample recommendation score
                </small>
              </div>

              {/* Summary */}
              <div className="recommendation-summary">
                <div className="recommendation-summary-icon">
                  <FaCheckCircle />
                </div>

                <div>
                  <h6>Strong overall value</h6>

                  <p>
                    Good balance between price, product rating, reviews and
                    seller information.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Decision Factors */}
          <div className="col-lg-7">
            <div className="recommendation-factors-card h-100">
              <div className="mb-4">
                <span className="recommendation-card-label">
                  DECISION FACTORS
                </span>

                <h4 className="recommendation-factors-heading mt-2">
                  What the system analyzes
                </h4>

                <p className="recommendation-factors-description mb-0">
                  Multiple factors help evaluate the overall value of available
                  product listings.
                </p>
              </div>

              <div className="row g-3">
                {factors.map((factor) => (
                  <div className="col-12 col-sm-6" key={factor.title}>
                    <div className="recommendation-factor h-100">
                      <div
                        className={`recommendation-factor-icon ${factor.className}`}
                      >
                        {factor.icon}
                      </div>

                      <div>
                        <h6>{factor.title}</h6>
                        <small>{factor.description}</small>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Bottom Note */}
              <div className="recommendation-note mt-4">
                <FaBrain />

                <p className="mb-0">
                  The final recommendation considers multiple factors instead of
                  relying on price alone.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export default RecommendationSection;
