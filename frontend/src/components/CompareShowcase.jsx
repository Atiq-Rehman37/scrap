import {
  FaBalanceScale,
  FaStar,
  FaCheckCircle,
  FaArrowRight,
  FaTags,
} from "react-icons/fa";

import { Link } from "react-router-dom";

const sampleProducts = [
  {
    name: "Men's Solid Color Hoodie",
    store: "Joom",
    price: "15,926",
    rating: "3.0",
    reviews: "1",
    image: "https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=400",
  },
  {
    name: "Casual Loose Sweatshirt",
    store: "Joom",
    price: "15,764",
    rating: "4.5",
    reviews: "4",
    image: "https://images.unsplash.com/photo-1578681994506-b8f463449011?w=400",
  },
  {
    name: "Carhartt Men's Jacket",
    store: "Zappos",
    price: "18,197",
    rating: "5.0",
    reviews: "23",
    image: "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=400",
  },
];

function CompareShowcase() {
  return (
    <section className="compare-showcase-section">
      <div className="container-fluid px-3 px-md-4">
        {/* Section Heading */}
        <div className="compare-showcase-heading text-center">
          <span className="compare-showcase-eyebrow">
            <FaBalanceScale /> SMART COMPARISON
          </span>

          <h2>
            Compare Products.
            <span> Choose Smarter.</span>
          </h2>

          <p>
            Compare prices, ratings, and product details from multiple online
            stores in one place.
          </p>
        </div>

        {/* Comparison Preview */}
        <div className="compare-showcase-card">
          <div className="compare-showcase-topbar">
            <div>
              <h5>Product Comparison</h5>
              <p>See how products compare side by side.</p>
            </div>

            <span className="compare-showcase-count">
              <FaBalanceScale /> 3 Products
            </span>
          </div>

          <div className="table-responsive">
            <table className="table compare-showcase-table mb-0">
              <thead>
                <tr>
                  <th>Product Details</th>

                  {sampleProducts.map((product) => (
                    <th key={product.name}>
                      <div className="showcase-product">
                        <div className="showcase-product-image">
                          <img src={product.image} alt={product.name} />
                        </div>

                        <h6>{product.name}</h6>
                        <span>{product.store}</span>
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                <tr>
                  <th>Price</th>

                  {sampleProducts.map((product, index) => (
                    <td
                      key={product.name}
                      className={index === 1 ? "showcase-best-price" : ""}
                    >
                      <strong>PKR {product.price}</strong>

                      {index === 1 && (
                        <span className="showcase-best-badge">
                          <FaCheckCircle /> Best Price
                        </span>
                      )}
                    </td>
                  ))}
                </tr>

                <tr>
                  <th>Rating</th>

                  {sampleProducts.map((product) => (
                    <td key={product.name}>
                      <span className="showcase-rating">
                        <FaStar /> {product.rating} / 5
                      </span>
                    </td>
                  ))}
                </tr>

                <tr>
                  <th>Reviews</th>

                  {sampleProducts.map((product) => (
                    <td key={product.name}>{product.reviews}</td>
                  ))}
                </tr>

                <tr>
                  <th>Availability</th>

                  {sampleProducts.map((product) => (
                    <td key={product.name}>
                      <span className="showcase-available">
                        <FaCheckCircle /> Available
                      </span>
                    </td>
                  ))}
                </tr>
              </tbody>
            </table>
          </div>

          {/* Bottom Note */}
          <div className="compare-showcase-footer">
            <div>
              <FaTags />
              <span>Find the right product at the right price.</span>
            </div>

            <Link to="/products">
              Explore Products <FaArrowRight />
            </Link>
          </div>
        </div>

        {/* Feature Highlights */}
        <div className="compare-showcase-features">
          <div>
            <FaBalanceScale />
            <h6>Side-by-Side Comparison</h6>
            <p>View multiple products together.</p>
          </div>

          <div>
            <FaTags />
            <h6>Compare Prices</h6>
            <p>Find the most affordable option.</p>
          </div>

          <div>
            <FaStar />
            <h6>Compare Ratings</h6>
            <p>Consider ratings and customer reviews.</p>
          </div>
        </div>
      </div>
    </section>
  );
}

export default CompareShowcase;
