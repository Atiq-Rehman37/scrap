import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  FaExternalLinkAlt,
  FaCheckCircle,
  FaHeart,
  FaBalanceScale,
} from "react-icons/fa";

import RatingStars from "./RatingStars";
import { useFavorites } from "../context/FavoritesContext";
import { useAuth } from "../context/AuthContext";
import { useCompare } from "../context/CompareContext";

function ProductCard({ product }) {
  const navigate = useNavigate();

  const { isAuthenticated } = useAuth();
  const { addFavorite, removeFavorite, isFavorite } = useFavorites();

  const { addToCompare, removeFromCompare, isInCompare, compareProducts } =
    useCompare();

  const [saving, setSaving] = useState(false);

  const favorite = isFavorite(product.id);
  const compared = isInCompare(product.id);
  const compareLimitReached = compareProducts.length >= 3;

  const handleFavorite = async () => {
    if (!isAuthenticated) {
      navigate("/login");
      return;
    }

    try {
      setSaving(true);

      if (favorite) {
        await removeFavorite(product.id);
      } else {
        await addFavorite(product.id);
      }
    } catch (error) {
      console.error("Error updating favorite:", error);
    } finally {
      setSaving(false);
    }
  };

  const handleCompare = () => {
    if (compared) {
      removeFromCompare(product.id);
      return;
    }

    if (compareLimitReached) {
      alert("You can compare a maximum of 3 products.");
      return;
    }

    addToCompare(product);
  };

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

          {/* Favorite Button */}
          <button
            type="button"
            onClick={handleFavorite}
            disabled={saving}
            className="btn btn-light position-absolute top-0 end-0 m-3 rounded-circle shadow-sm"
            title={favorite ? "Remove from favorites" : "Add to favorites"}
            aria-label={favorite ? "Remove from favorites" : "Add to favorites"}
          >
            <FaHeart className={favorite ? "text-danger" : "text-secondary"} />
          </button>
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

          {/* Compare Button */}
          <button
            type="button"
            onClick={handleCompare}
            className={`btn w-100 mb-2 ${
              compared ? "btn-success" : "btn-outline-success"
            }`}
          >
            <FaBalanceScale className="me-2" />
            {compared ? "Added to Compare" : "Compare"}
          </button>

          {/* Product Link */}
          <a
            href={product.product_url}
            target="_blank"
            rel="noopener noreferrer"
            className="btn w-100 mt-auto"
            style={{ backgroundColor: "#036563", color: "#fff" }}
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
