import { FaExternalLinkAlt, FaCheckCircle } from "react-icons/fa";

import RatingStars from "./RatingStars";

function ProductCard({ product }) {
  return (
    <div className="col-sm-6 col-lg-4 col-xl-3">
      <div className="card product-card h-100 border-0 shadow-sm rounded-4 overflow-hidden">
        {/* Product Image */}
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

        {/* Product Information */}
        <div className="card-body d-flex flex-column p-4">
          {/* Product Title */}
          <h6 className="product-title fw-semibold mb-3">{product.title}</h6>

          {/* Rating */}
          <div className="d-flex align-items-center mb-3">
            <RatingStars rating={product.rating} />

            <span className="fw-semibold small ms-1">
              {product.rating ?? "N/A"}
            </span>

            {product.reviews_count && (
              <span className="text-secondary small ms-2">
                {product.reviews_count.toLocaleString()} reviews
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

export default ProductCard;
