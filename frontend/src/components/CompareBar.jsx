import { Link } from "react-router-dom";
import { FaBalanceScale, FaTimes } from "react-icons/fa";
import { useCompare } from "../context/CompareContext";

function CompareBar() {
  const { compareProducts, removeFromCompare, clearCompare } = useCompare();

  if (compareProducts.length === 0) {
    return null;
  }

  return (
    <div className="compare-bar shadow-lg">
      <div className="container d-flex align-items-center justify-content-between flex-wrap gap-3">
        <div>
          <div className="fw-bold">
            <FaBalanceScale className="me-2" />
            Compare Products ({compareProducts.length}/3)
          </div>

          <div className="d-flex flex-wrap gap-2 mt-2">
            {compareProducts.map((product) => (
              <span key={product.id} className="compare-item">
                {product.title.length > 25
                  ? product.title.substring(0, 25) + "..."
                  : product.title}

                <button
                  type="button"
                  onClick={() => removeFromCompare(product.id)}
                  title="Remove product"
                >
                  <FaTimes />
                </button>
              </span>
            ))}
          </div>
        </div>

        <div className="d-flex gap-2">
          <button
            type="button"
            className="btn btn-outline-danger"
            onClick={clearCompare}
          >
            Clear All
          </button>

          <Link to="/compare" className="btn btn-success">
            Compare Now
          </Link>
        </div>
      </div>
    </div>
  );
}

export default CompareBar;
