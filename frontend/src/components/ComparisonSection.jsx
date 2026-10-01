import {
  FaLaptop,
  FaStar,
  FaCheckCircle,
  FaExternalLinkAlt,
} from "react-icons/fa";

function ComparisonSection() {
  return (
    <section className="py-3 bg-white">
      <div className="container py-5">
        {/* Section Heading */}
        <div className="row align-items-end mb-5">
          <div className="col-lg-7">
            <span className="badge comparison-badge px-3 py-2">
              SMART COMPARISON
            </span>

            <h2 className="display-6 fw-bold mt-3 mb-3 comparison-title">
              Compare Before
              <span className="comparison-highlight"> You Buy.</span>
            </h2>

            <p className="text-secondary mb-0">
              View product information from different stores in one place and
              quickly understand how each offer compares.
            </p>
          </div>
        </div>

        {/* Comparison Card */}
        <div className="card comparison-card border-0 shadow rounded-4 overflow-hidden">
          {/* Product Header */}
          <div className="p-4 border-bottom">
            <div className="row align-items-center">
              <div className="col-md-7">
                <div className="d-flex align-items-center gap-3">
                  <div className="comparison-product-icon rounded-3 p-3 fs-2">
                    <FaLaptop />
                  </div>

                  <div>
                    <h5 className="fw-bold mb-1">Lenovo Gaming Laptop</h5>

                    <p className="text-secondary small mb-0">
                      Same product • Multiple stores
                    </p>
                  </div>
                </div>
              </div>

              <div className="col-md-5 mt-3 mt-md-0 text-md-end">
                <span className="badge comparison-store-count px-3 py-2">
                  <FaCheckCircle className="me-1" />4 Stores Compared
                </span>
              </div>
            </div>
          </div>

          {/* Comparison Table */}
          <div className="table-responsive">
            <table className="table align-middle mb-0">
              <thead className="comparison-table-header">
                <tr>
                  <th className="ps-4">Store</th>

                  <th>Price</th>

                  <th>Rating</th>

                  <th>Reviews</th>

                  <th>Availability</th>

                  <th className="text-end pe-4">Action</th>
                </tr>
              </thead>

              <tbody>
                {/* Store 1 */}
                <tr>
                  <td className="ps-4 fw-semibold">Amazon</td>

                  <td className="fw-bold">$899</td>

                  <td>
                    <span className="text-warning">
                      <FaStar />
                    </span>{" "}
                    4.6
                  </td>

                  <td>1,240</td>

                  <td>
                    <span className="badge bg-success-subtle text-success">
                      Available
                    </span>
                  </td>

                  <td className="text-end pe-4">
                    <button className="btn btn-sm comparison-outline-button">
                      View
                      <FaExternalLinkAlt className="ms-2" />
                    </button>
                  </td>
                </tr>

                {/* Store 2 */}
                <tr>
                  <td className="ps-4 fw-semibold">Daraz</td>

                  <td className="fw-bold">$929</td>

                  <td>
                    <span className="text-warning">
                      <FaStar />
                    </span>{" "}
                    4.8
                  </td>

                  <td>2,031</td>

                  <td>
                    <span className="badge bg-success-subtle text-success">
                      Available
                    </span>
                  </td>

                  <td className="text-end pe-4">
                    <button className="btn btn-sm comparison-outline-button">
                      View
                      <FaExternalLinkAlt className="ms-2" />
                    </button>
                  </td>
                </tr>

                {/* Store 3 */}
                <tr className="comparison-recommended-row">
                  <td className="ps-4">
                    <div className="d-flex align-items-center gap-2">
                      <span className="fw-semibold">PriceOye</span>

                      <span className="badge comparison-recommended-badge">
                        Recommended
                      </span>
                    </div>
                  </td>

                  <td className="fw-bold comparison-price">$879</td>

                  <td>
                    <span className="text-warning">
                      <FaStar />
                    </span>{" "}
                    4.7
                  </td>

                  <td>1,856</td>

                  <td>
                    <span className="badge bg-success-subtle text-success">
                      Available
                    </span>
                  </td>

                  <td className="text-end pe-4">
                    <button className="btn btn-sm comparison-primary-button">
                      View
                      <FaExternalLinkAlt className="ms-2" />
                    </button>
                  </td>
                </tr>

                {/* Store 4 */}
                <tr>
                  <td className="ps-4 fw-semibold">Outfitters</td>

                  <td className="fw-bold">$915</td>

                  <td>
                    <span className="text-warning">
                      <FaStar />
                    </span>{" "}
                    4.5
                  </td>

                  <td>987</td>

                  <td>
                    <span className="badge bg-warning-subtle text-warning-emphasis">
                      Limited
                    </span>
                  </td>

                  <td className="text-end pe-4">
                    <button className="btn btn-sm comparison-outline-button">
                      View
                      <FaExternalLinkAlt className="ms-2" />
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Comparison Footer */}
          <div className="p-4 comparison-footer border-top">
            <div className="row align-items-center">
              <div className="col-md-8">
                <div className="d-flex align-items-start gap-3">
                  <div className="comparison-check-icon fs-4">
                    <FaCheckCircle />
                  </div>

                  <div>
                    <h6 className="fw-bold mb-1">
                      Why this product is recommended
                    </h6>

                    <p className="text-secondary small mb-0">
                      The recommendation considers multiple factors including
                      price, ratings, reviews and seller data.
                    </p>
                  </div>
                </div>
              </div>

              <div className="col-md-4 text-md-end mt-3 mt-md-0">
                <span className="fw-bold comparison-best-value">
                  Best overall value
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export default ComparisonSection;
