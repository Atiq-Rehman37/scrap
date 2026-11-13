import { Link } from "react-router-dom";
import {
  FaArrowLeft,
  FaExternalLinkAlt,
  FaTrash,
  FaBalanceScale,
  FaStar,
  FaTag,
  FaChartLine,
  FaCheckCircle,
} from "react-icons/fa";

import { useCompare } from "../context/CompareContext";
import "../styles/Compare.css";

function Compare() {
  const { compareProducts, removeFromCompare, clearCompare } = useCompare();

  // Show only the first 6 words of the product name
  const shortTitle = (title, wordLimit = 6) => {
    const words = (title || "Unknown Product").trim().split(/\s+/);

    return words.length > wordLimit
      ? words.slice(0, wordLimit).join(" ") + "..."
      : title || "Unknown Product";
  };

  const formatPrice = (price) => Number(price || 0).toLocaleString("en-PK");

  if (compareProducts.length === 0) {
    return (
      <div className="container compare-empty-page">
        <div className="compare-empty-card text-center">
          <div className="compare-empty-icon">
            <FaBalanceScale />
          </div>

          <h3>No Products to Compare</h3>

          <p>
            Select products from different stores and compare their prices,
            ratings, and details in one place.
          </p>

          <Link to="/products" className="btn compare-primary-btn">
            Browse Products
          </Link>
        </div>
      </div>
    );
  }

  // Find the product with the lowest price
  const cheapestProduct = [...compareProducts].reduce((lowest, product) =>
    Number(product.price) < Number(lowest.price) ? product : lowest,
  );

  // Find the highest-rated product
  const ratedProducts = compareProducts.filter(
    (product) =>
      product.rating !== null &&
      product.rating !== undefined &&
      product.rating !== "",
  );

  const highestRatedProduct = ratedProducts.length
    ? ratedProducts.reduce((best, product) =>
        Number(product.rating) > Number(best.rating) ? product : best,
      )
    : null;

  // Calculate price difference
  const prices = compareProducts.map((product) => Number(product.price || 0));

  const priceDifference = Math.max(...prices) - Math.min(...prices);

  const comparisonFields = [
    { label: "Brand", key: "brand" },
    { label: "Store", key: "store" },
    { label: "Price", key: "price", type: "price" },
    { label: "Customer Rating", key: "rating", type: "rating" },
    { label: "Reviews", key: "reviews_count" },
    { label: "Availability", key: "availability", type: "availability" },
  ];

  return (
    <div className="container compare-page py-5">
      {/* Page Header */}
      <div className="compare-header">
        <div>
          <span className="compare-eyebrow">PRICEWISE COMPARISON</span>
          <h2>Compare Products</h2>
          <p>
            Compare prices, ratings, and product details before making your
            purchase.
          </p>
        </div>

        <div className="compare-header-actions">
          <span className="compare-count">
            <FaBalanceScale />
            {compareProducts.length} of 3 products
          </span>

          <button className="btn compare-clear-btn" onClick={clearCompare}>
            <FaTrash className="me-2" />
            Clear All
          </button>
        </div>
      </div>

      {/* Comparison Insights */}
      <div className="row g-3 compare-insights">
        <div className="col-md-4">
          <div className="insight-card">
            <div className="insight-icon price-icon">
              <FaTag />
            </div>

            <div>
              <span>Lowest Price</span>
              <h6 title={cheapestProduct.title}>
                {shortTitle(cheapestProduct.title)}
              </h6>
              <strong>PKR {formatPrice(cheapestProduct.price)}</strong>
            </div>
          </div>
        </div>

        <div className="col-md-4">
          <div className="insight-card">
            <div className="insight-icon rating-icon">
              <FaStar />
            </div>

            <div>
              <span>Highest Rating</span>
              <h6 title={highestRatedProduct?.title}>
                {highestRatedProduct
                  ? shortTitle(highestRatedProduct.title)
                  : "No ratings available"}
              </h6>
              <strong>
                {highestRatedProduct
                  ? `${highestRatedProduct.rating} / 5`
                  : "N/A"}
              </strong>
            </div>
          </div>
        </div>

        <div className="col-md-4">
          <div className="insight-card">
            <div className="insight-icon difference-icon">
              <FaChartLine />
            </div>

            <div>
              <span>Price Difference</span>
              <h6>Between selected products</h6>
              <strong>PKR {formatPrice(priceDifference)}</strong>
            </div>
          </div>
        </div>
      </div>

      {/* Comparison Table */}
      <div className="compare-table-section">
        <div className="compare-table-heading">
          <div>
            <h5>Product Comparison</h5>
            <p>Review the details of your selected products.</p>
          </div>

          <span>{compareProducts.length} Products Selected</span>
        </div>

        <div className="table-responsive">
          <table className="table table-hover align-middle compare-table mb-0">
            <thead>
              <tr>
                <th className="compare-label-column">Product Details</th>

                {compareProducts.map((product) => (
                  <th key={product.id}>
                    <div className="compare-product-heading">
                      <div className="compare-image-wrapper">
                        {product.image_url ? (
                          <img
                            src={product.image_url}
                            alt={product.title || "Product"}
                            onError={(e) => {
                              e.currentTarget.style.display = "none";
                            }}
                          />
                        ) : (
                          <span className="compare-image-placeholder">
                            No Image
                          </span>
                        )}
                      </div>

                      <h6 title={product.title}>
                        {shortTitle(product.title, 7)}
                      </h6>

                      <button
                        type="button"
                        className="compare-remove-btn"
                        onClick={() => removeFromCompare(product.id)}
                      >
                        <FaTrash />
                        Remove
                      </button>
                    </div>
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {comparisonFields.map((field) => (
                <tr key={field.key}>
                  <th className="compare-row-label">{field.label}</th>

                  {compareProducts.map((product) => {
                    const isCheapest =
                      field.type === "price" &&
                      Number(product.price) === Number(cheapestProduct.price);

                    return (
                      <td
                        key={product.id}
                        className={isCheapest ? "cheapest-price-cell" : ""}
                      >
                        {field.type === "price" ? (
                          <div className="compare-price-value">
                            <strong>PKR {formatPrice(product.price)}</strong>

                            {isCheapest && (
                              <span className="best-price-badge">
                                <FaCheckCircle />
                                Best Price
                              </span>
                            )}
                          </div>
                        ) : field.type === "rating" ? (
                          product.rating !== null &&
                          product.rating !== undefined &&
                          product.rating !== "" ? (
                            <span className="compare-rating">
                              <FaStar />
                              {product.rating} / 5
                            </span>
                          ) : (
                            "N/A"
                          )
                        ) : field.type === "availability" ? (
                          <span className="compare-availability">
                            {product.availability || "N/A"}
                          </span>
                        ) : (
                          (product[field.key] ?? "N/A")
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))}

              {/* Buy Product */}
              <tr>
                <th className="compare-row-label">Buy Product</th>

                {compareProducts.map((product) => (
                  <td key={product.id}>
                    <a
                      href={product.product_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="compare-buy-btn"
                    >
                      View Product
                      <FaExternalLinkAlt />
                    </a>
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      {/* Bottom Actions */}
      <div className="compare-bottom-actions">
        <Link to="/products" className="compare-back-btn">
          <FaArrowLeft />
          Continue Shopping
        </Link>

        <span>Compare products and choose what works best for you.</span>
      </div>
    </div>
  );
}

export default Compare;
