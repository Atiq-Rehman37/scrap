import { useEffect, useState } from "react";
import { useProducts } from "../context/ProductContext";
import {
  FaFilter,
  FaStore,
  FaChevronLeft,
  FaChevronRight,
  FaRobot,
} from "react-icons/fa";
import ProductCard from "../components/ProductCard";
import ProductFilters from "../components/ProductFilters";
import AIProductCard from "../components/AIProductCard";
const PRODUCTS_PER_PAGE = 12;
const DEFAULT_FILTERS = {
  store: "all",
  minPrice: "",
  maxPrice: "",
  rating: "",
  sort: "",
};
function Products() {
  const {
    query,
    products,
    productsFound,
    aiRecommendations,
    aiProductType,
    aiCandidatesFound,
    loading,
    error,
  } = useProducts();
  const [activeTab, setActiveTab] = useState("all");
  const [currentPage, setCurrentPage] = useState(1);
  // Values currently being edited in offcanvas
  const [filters, setFilters] = useState(DEFAULT_FILTERS);
  // Values actually applied to products
  const [appliedFilters, setAppliedFilters] = useState(DEFAULT_FILTERS);
  // =========================
  // STORE TAB PRODUCTS
  // =========================
  const getStoreProducts = () => {
    if (activeTab === "amazon") {
      return products.filter((product) => product.store === "Amazon");
    }
    if (activeTab === "daraz") {
      return products.filter((product) => product.store === "Daraz");
    }
    if (activeTab === "priceoye") {
      return products.filter((product) => product.store === "PriceOye");
    }

    if (activeTab === "laam") {
      return products.filter(
        (product) => product.store?.toLowerCase() === "laam",
      );
    }
    return products;
  };
  const storeProducts = getStoreProducts();
  // =========================
  // FILTER PRODUCTS
  // =========================
  const getFilteredProducts = () => {
    let result = [...storeProducts];
    // Store filter
    if (appliedFilters.store !== "all") {
      result = result.filter(
        (product) => product.store === appliedFilters.store,
      );
    }
    // Minimum price
    if (appliedFilters.minPrice !== "") {
      result = result.filter(
        (product) => Number(product.price) >= Number(appliedFilters.minPrice),
      );
    }
    // Maximum price
    if (appliedFilters.maxPrice !== "") {
      result = result.filter(
        (product) => Number(product.price) <= Number(appliedFilters.maxPrice),
      );
    }
    // Rating
    if (appliedFilters.rating !== "") {
      result = result.filter(
        (product) => Number(product.rating) >= Number(appliedFilters.rating),
      );
    }
    // =========================
    // SORTING
    // =========================
    if (appliedFilters.sort === "price-low") {
      result.sort((a, b) => Number(a.price) - Number(b.price));
    }
    if (appliedFilters.sort === "price-high") {
      result.sort((a, b) => Number(b.price) - Number(a.price));
    }
    if (appliedFilters.sort === "rating-high") {
      result.sort((a, b) => Number(b.rating) - Number(a.rating));
    }
    if (appliedFilters.sort === "reviews-high") {
      result.sort((a, b) => Number(b.reviews_count) - Number(a.reviews_count));
    }
    return result;
  };
  const visibleProducts = getFilteredProducts();
  // =========================
  // PAGINATION
  // =========================
  const totalPages = Math.ceil(visibleProducts.length / PRODUCTS_PER_PAGE);
  const startIndex = (currentPage - 1) * PRODUCTS_PER_PAGE;
  const paginatedProducts = visibleProducts.slice(
    startIndex,
    startIndex + PRODUCTS_PER_PAGE,
  );
  // =========================
  // RESET PAGE
  // =========================
  useEffect(() => {
    setCurrentPage(1);
  }, [activeTab, query, appliedFilters]);
  // =========================
  // TAB CHANGE
  // =========================
  const handleTabChange = (tab) => {
    setActiveTab(tab);
    // Store is already controlled by tabs,
    // so reset store filter when switching tabs.
    setFilters((previous) => ({
      ...previous,
      store: "all",
    }));
    setAppliedFilters((previous) => ({
      ...previous,
      store: "all",
    }));
  };
  // =========================
  // APPLY FILTERS
  // =========================
  const handleApplyFilters = () => {
    setAppliedFilters({
      ...filters,
    });
    setCurrentPage(1);
  };
  // =========================
  // RESET FILTERS
  // =========================
  const handleResetFilters = () => {
    setFilters(DEFAULT_FILTERS);
    setAppliedFilters(DEFAULT_FILTERS);
    setCurrentPage(1);
  };
  // =========================
  // PAGE CHANGE
  // =========================
  const handlePageChange = (page) => {
    if (page < 1 || page > totalPages) {
      return;
    }
    setCurrentPage(page);
    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };
  // =========================
  // SECTION TITLE
  // =========================
  const getSectionTitle = () => {
    if (activeTab === "amazon") {
      return "Amazon Products";
    }
    if (activeTab === "daraz") {
      return "Daraz Products";
    }
    if (activeTab === "priceoye") {
      return "PriceOye Products";
    }

    if (activeTab === "laam") {
      return "LAAM Products";
    }
    return "All Products";
  };
  // =========================
  // ACTIVE FILTER CHECK
  // =========================
  const hasActiveFilters =
    appliedFilters.store !== "all" ||
    appliedFilters.minPrice !== "" ||
    appliedFilters.maxPrice !== "" ||
    appliedFilters.rating !== "" ||
    appliedFilters.sort !== "";
  return (
    <main>
      {/* =========================
          PAGE HEADER
      ========================== */}
      <section className="bg-light border-bottom">
        <div className="container py-5">
          <div className="row align-items-end">
            <div className="col-lg-8">
              <span className="badge text-secondary bg-primary-subtle px-3 py-2">
                PRODUCT COMPARISON
              </span>
              <h1 className="display-6 fw-bold mt-3 mb-2">
                {query ? `Results for "${query}"` : "Latest Products"}
              </h1>
              <p className="text-secondary mb-0">
                Compare products, prices, ratings and sellers from multiple
                online stores.
              </p>
            </div>
            <div className="col-lg-4 text-lg-end mt-4 mt-lg-0">
              {!loading && productsFound > 0 && (
                <span className="text-secondary">
                  {productsFound} products found
                </span>
              )}
            </div>
          </div>
        </div>
      </section>
      {/* =========================
          PRODUCTS
      ========================== */}
      <section className="py-5">
        <div className="container">
          {/* =========================
              AI SMART RECOMMENDATIONS
          ========================== */}
          {!loading && !error && query && aiRecommendations.length > 0 && (
            <div className="mb-5 pb-5 border-bottom">
              {/* AI HEADER */}
              <div className="d-flex flex-column flex-lg-row justify-content-between align-items-lg-end gap-3 mb-4">
                <div>
                  <span className="badge ai-powered-badge px-3 py-2 mb-3">
                    <FaRobot className="me-2" />
                    AI POWERED
                  </span>
                  <h2 className="fw-bold mb-2">Smart Recommendations</h2>
                  <p className="text-secondary mb-0">
                    Top matches for "{query}" based on price, rating, reviews
                    and availability.
                  </p>
                </div>
                <div className="text-lg-end">
                  {aiProductType && (
                    <div className="fw-semibold mb-1">{aiProductType}</div>
                  )}
                  <small className="text-secondary">
                    {aiCandidatesFound} relevant products analyzed
                  </small>
                </div>
              </div>
              {/* AI PRODUCT GRID */}
              <div className="row g-4">
                {aiRecommendations.slice(0, 4).map((product, index) => (
                  <AIProductCard
                    key={product.product_url || `ai-recommendation-${index}`}
                    product={product}
                    rank={index + 1}
                  />
                ))}
              </div>
            </div>
          )}
          {/* =========================
              STORE TABS + FILTER
          ========================== */}
          <div className="d-flex flex-column flex-lg-row justify-content-between gap-3 mb-5">
            <div className="nav nav-pills gap-2">
              <button
                type="button"
                className={`nav-link ${activeTab === "all" ? "active" : ""}`}
                onClick={() => handleTabChange("all")}
              >
                <FaStore className="me-2" />
                All Products
              </button>
              <button
                type="button"
                className={`nav-link ${activeTab === "amazon" ? "active" : ""}`}
                onClick={() => handleTabChange("amazon")}
              >
                Amazon
              </button>
              <button
                type="button"
                className={`nav-link ${activeTab === "daraz" ? "active" : ""}`}
                onClick={() => handleTabChange("daraz")}
              >
                Daraz
              </button>
              <button
                type="button"
                className={`nav-link ${
                  activeTab === "priceoye" ? "active" : ""
                }`}
                onClick={() => handleTabChange("priceoye")}
              >
                PriceOye
              </button>

              <button
                type="button"
                className={`nav-link ${activeTab === "laam" ? "active" : ""}`}
                onClick={() => handleTabChange("laam")}
              >
                LAAM
              </button>
            </div>
            {/* FILTER BUTTON */}
            <button
              type="button"
              className="btn btn-outline-secondary position-relative"
              data-bs-toggle="offcanvas"
              data-bs-target="#productFilters"
              aria-controls="productFilters"
            >
              <FaFilter className="me-2" />
              Filters
              {hasActiveFilters && (
                <span className="position-absolute top-0 start-100 translate-middle p-1 bg-success border border-light rounded-circle">
                  <span className="visually-hidden">Filters active</span>
                </span>
              )}
            </button>
          </div>
          {/* =========================
              LOADING
          ========================== */}
          {loading && (
            <div className="product-search-loader text-center py-5">
              <div className="loader-animation mx-auto">
                <iframe
                  src="https://lottie.host/embed/c9cc7bc6-8af3-40df-b565-690295d25ce3/Ct0pksAgV5.json"
                  title="Searching products"
                  className="loader-lottie"
                ></iframe>
              </div>
              <h4 className="fw-bold mt-3 mb-2">
                Searching across multiple stores...
              </h4>
              <p className="text-secondary mb-2">
                We're checking Amazon, Daraz, PriceOye and LAAM for the best
                matches.
              </p>
              {query && (
                <span className="searching-query">Searching for "{query}"</span>
              )}
            </div>
          )}
          {/* =========================
              ERROR
          ========================== */}
          {!loading && error && (
            <div className="alert alert-danger">{error}</div>
          )}
          {/* =========================
              PRODUCT RESULTS
          ========================== */}
          {!loading && !error && visibleProducts.length > 0 && (
            <>
              <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-end gap-2 mb-4">
                <div>
                  <h3 className="fw-bold mb-1">{getSectionTitle()}</h3>
                  <p className="text-secondary mb-0">
                    {visibleProducts.length} products available
                  </p>
                </div>
                {totalPages > 1 && (
                  <small className="text-secondary">
                    Page {currentPage} of {totalPages}
                  </small>
                )}
              </div>
              {/* PRODUCT GRID */}
              <div className="row g-4">
                {paginatedProducts.map((product, index) => (
                  <ProductCard
                    key={
                      product.id ||
                      product.product_url ||
                      `${activeTab}-${startIndex + index}`
                    }
                    product={product}
                  />
                ))}
              </div>
              {/* =========================
                    PAGINATION
                ========================== */}
              {totalPages > 1 && (
                <nav className="mt-5" aria-label="Product pagination">
                  <ul className="pagination justify-content-center flex-wrap gap-1">
                    {/* PREVIOUS */}
                    <li
                      className={`page-item ${
                        currentPage === 1 ? "disabled" : ""
                      }`}
                    >
                      <button
                        type="button"
                        className="page-link"
                        disabled={currentPage === 1}
                        onClick={() => handlePageChange(currentPage - 1)}
                      >
                        <FaChevronLeft className="me-1" />
                        Previous
                      </button>
                    </li>
                    {/* PAGE NUMBERS */}
                    {Array.from(
                      {
                        length: totalPages,
                      },
                      (_, index) => {
                        const page = index + 1;
                        return (
                          <li
                            className={`page-item ${
                              currentPage === page ? "active" : ""
                            }`}
                            key={page}
                          >
                            <button
                              type="button"
                              className="page-link"
                              onClick={() => handlePageChange(page)}
                            >
                              {page}
                            </button>
                          </li>
                        );
                      },
                    )}
                    {/* NEXT */}
                    <li
                      className={`page-item ${
                        currentPage === totalPages ? "disabled" : ""
                      }`}
                    >
                      <button
                        type="button"
                        className="page-link"
                        disabled={currentPage === totalPages}
                        onClick={() => handlePageChange(currentPage + 1)}
                      >
                        Next
                        <FaChevronRight className="ms-1" />
                      </button>
                    </li>
                  </ul>
                </nav>
              )}
            </>
          )}
          {/* =========================
              NO RESULTS
          ========================== */}
          {!loading && !error && visibleProducts.length === 0 && (
            <div className="text-center py-5">
              <div
                className="mx-auto mb-4 d-flex align-items-center justify-content-center rounded-circle bg-light"
                style={{
                  width: "90px",
                  height: "90px",
                }}
              >
                <FaStore size={32} className="text-secondary" />
              </div>
              <h5 className="fw-bold">No products found</h5>
              <p className="text-secondary mb-3">
                No products are available for this store or the selected
                filters.
              </p>
              {hasActiveFilters && (
                <button
                  type="button"
                  className="btn btn-primary"
                  onClick={handleResetFilters}
                >
                  Clear Filters
                </button>
              )}
            </div>
          )}
        </div>
      </section>
      {/* =========================
          FILTER OFFCANVAS
      ========================== */}
      <ProductFilters
        filters={filters}
        setFilters={setFilters}
        onApply={handleApplyFilters}
        onReset={handleResetFilters}
      />
    </main>
  );
}
export default Products;
