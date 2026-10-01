import {
  FaExternalLinkAlt,
  FaCheckCircle,
  FaRobot,
  FaCrown,
} from "react-icons/fa";

import RatingStars from "./RatingStars";

function AIProductCard({ product, rank }) {
  const matchPercentage = Math.round(
    Number(product.query_match_score || 0) * 100,
  );

  const isBestMatch = rank === 1;

  return (
    <div className="col-sm-6 col-lg-4 col-xl-3">
      <div className="card product-card ai-product-card h-100 border-0 shadow-sm rounded-4 overflow-hidden position-relative">
        {/* =========================
            AI RANK BADGE
        ========================== */}

        <div className="ai-rank-badge">
          {isBestMatch ? (
            <>
              <FaCrown className="me-1" />
              BEST MATCH
            </>
          ) : (
            <>
              <FaRobot className="me-1" />#{rank} AI PICK
            </>
          )}
        </div>

        {/* =========================
            PRODUCT IMAGE
        ========================== */}

        <div className="product-image-wrapper position-relative bg-light">
          <img
            src={product.image_url}
            alt={product.title}
            className="product-image"
          />

          {/* Store Badge */}

          <span className="store-badge position-absolute top-0 start-0 m-3 badge bg-white text-dark shadow-sm">
            {product.store}
          </span>
        </div>

        {/* =========================
            PRODUCT INFORMATION
        ========================== */}

        <div className="card-body d-flex flex-column p-4">
          {/* Product Title */}

          <h6 className="product-title fw-semibold mb-3">{product.title}</h6>

          {/* Rating */}

          <div className="d-flex align-items-center mb-3">
            <RatingStars rating={product.rating} />

            <span className="fw-semibold small ms-1">
              {product.rating ?? "N/A"}
            </span>

            {product.reviews_count > 0 && (
              <span className="text-secondary small ms-2">
                {Number(product.reviews_count).toLocaleString()} reviews
              </span>
            )}
          </div>

          {/* Price */}

          <div className="mb-3">
            <small className="text-secondary d-block mb-1">Price</small>

            <div className="d-flex align-items-baseline gap-1">
              <span className="text-secondary small">PKR</span>

              <span className="product-price fw-bold">
                {Number(product.price).toLocaleString()}
              </span>
            </div>
          </div>

          {/* =========================
              AI INFORMATION
          ========================== */}

          <div className="ai-card-info rounded-3 p-3 mb-3">
            <div className="d-flex justify-content-between align-items-center mb-2">
              <span className="small text-secondary">Recommendation</span>

              <span
                className={`badge ${
                  product.recommendation_tier === "High"
                    ? "bg-success-subtle text-success"
                    : product.recommendation_tier === "Medium"
                      ? "bg-warning-subtle text-warning-emphasis"
                      : "bg-secondary-subtle text-secondary"
                }`}
              >
                {product.recommendation_tier || "N/A"}
              </span>
            </div>

            <div className="d-flex justify-content-between align-items-center">
              <span className="small text-secondary">Search Match</span>

              <span className="fw-bold small">{matchPercentage}%</span>
            </div>

            {/* Match Progress */}

            <div className="progress mt-2" style={{ height: "5px" }}>
              <div
                className="progress-bar"
                role="progressbar"
                style={{
                  width: `${matchPercentage}%`,
                }}
                aria-valuenow={matchPercentage}
                aria-valuemin="0"
                aria-valuemax="100"
              />
            </div>
          </div>

          {/* Availability */}

          {product.availability && (
            <div className="mb-4">
              <span className="availability-badge">
                <FaCheckCircle className="me-1" size={12} />

                {product.availability}
              </span>
            </div>
          )}

          {/* Product Link */}

          <a
            href={product.product_url}
            target="_blank"
            rel="noopener noreferrer"
            className="btn btn-primary product-button w-100 mt-auto"
          >
            View Product
            <FaExternalLinkAlt className="ms-2" size={12} />
          </a>
        </div>
      </div>
    </div>
  );
}

export default AIProductCard;
