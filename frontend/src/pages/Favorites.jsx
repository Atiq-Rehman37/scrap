import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  FaHeart,
  FaShoppingBag,
  FaArrowRight,
  FaTrashAlt,
  FaExternalLinkAlt,
} from "react-icons/fa";

import { useFavorites } from "../context/FavoritesContext";
import RatingStars from "../components/RatingStars";
import "../styles/Favorites.css";

function Favorites() {
  const { favorites, loading, removeFavorite } = useFavorites();
  const [sortBy, setSortBy] = useState("recent");

  const sortedFavorites = useMemo(() => {
    const items = [...favorites];

    if (sortBy === "lowest") {
      return items.sort(
        (a, b) =>
          (a.price == null ? Infinity : Number(a.price)) -
          (b.price == null ? Infinity : Number(b.price)),
      );
    }

    if (sortBy === "highest") {
      return items.sort(
        (a, b) => Number(b.rating ?? 0) - Number(a.rating ?? 0),
      );
    }

    return items;
  }, [favorites, sortBy]);

  const handleRemove = async (productId) => {
    try {
      await removeFavorite(productId);
    } catch (error) {
      console.error("Unable to remove favorite:", error);
    }
  };

  return (
    <main className="favorites-page">
      <div className="container">
        {/* Header */}
        <section className="favorites-header">
          <div className="favorites-header-content">
            <span className="favorites-eyebrow">
              <FaHeart /> YOUR PERSONAL COLLECTION
            </span>

            <h1>Your Saved Products</h1>

            <p>
              Keep track of products you love and compare them whenever you're
              ready to buy.
            </p>
          </div>

          <Link to="/products" className="favorites-explore">
            Explore Products <FaArrowRight />
          </Link>
        </section>

        {/* Summary */}
        <section className="favorites-summary">
          <div className="favorites-summary-icon">
            <FaHeart />
          </div>

          <div className="favorites-summary-content">
            <span>YOUR COLLECTION</span>
            <h3>{favorites.length} Saved Products</h3>
            <p>Products you've bookmarked for later.</p>
          </div>

          <div className="favorites-summary-count">{favorites.length}</div>
        </section>

        {/* Wishlist Toolbar */}
        <section className="favorites-toolbar">
          <div>
            <h2>Your Wishlist</h2>
            <p>{favorites.length} products saved</p>
          </div>

          {favorites.length > 0 && (
            <select
              className="favorites-sort"
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              aria-label="Sort favorites"
            >
              <option value="recent">Recently added</option>
              <option value="lowest">Lowest price</option>
              <option value="highest">Highest rated</option>
            </select>
          )}
        </section>

        {/* Loading */}
        {loading && (
          <div className="favorites-loading">
            <div className="spinner-border text-success" role="status">
              <span className="visually-hidden">Loading...</span>
            </div>
            <p>Loading your wishlist...</p>
          </div>
        )}

        {/* Empty State */}
        {!loading && favorites.length === 0 && (
          <section className="favorites-empty">
            <div className="favorites-empty-icon">
              <FaShoppingBag />
            </div>

            <h3>Your wishlist is waiting</h3>

            <p>
              You haven't saved any products yet. Explore products and tap the
              heart icon to add your favorites here.
            </p>

            <Link to="/products" className="favorites-empty-btn">
              Explore Products <FaArrowRight />
            </Link>
          </section>
        )}

        {/* Product Grid */}
        {!loading && favorites.length > 0 && (
          <section className="favorites-grid">
            {sortedFavorites.map((product) => (
              <article className="favorite-product-card" key={product.id}>
                <div className="favorite-product-image">
                  <img src={product.image_url} alt={product.title} />

                  <span className="favorite-store-badge">{product.store}</span>

                  <button
                    type="button"
                    className="favorite-remove-btn"
                    onClick={() => handleRemove(product.id)}
                    title="Remove from wishlist"
                    aria-label="Remove from wishlist"
                  >
                    <FaTrashAlt />
                  </button>
                </div>

                <div className="favorite-product-body">
                  {product.brand && (
                    <span className="favorite-product-brand">
                      {product.brand}
                    </span>
                  )}

                  <h3>{product.title}</h3>

                  <div className="favorite-rating">
                    <RatingStars rating={product.rating} />
                    <span>{product.rating ?? "N/A"}</span>
                  </div>

                  <div className="favorite-price">
                    <span>Current price</span>
                    <h4>
                      PKR{" "}
                      {product.price != null
                        ? Number(product.price).toLocaleString()
                        : "N/A"}
                    </h4>
                  </div>

                  <a
                    href={product.product_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="favorite-view-btn"
                  >
                    View Product <FaExternalLinkAlt />
                  </a>
                </div>
              </article>
            ))}
          </section>
        )}
      </div>
    </main>
  );
}

export default Favorites;
