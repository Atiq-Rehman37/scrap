import { useEffect, useMemo, useState } from "react";
import { useProducts } from "../context/ProductContext";
import {
  FaFilter,
  FaStore,
  FaChevronLeft,
  FaChevronRight,
  FaRobot,
  FaGlobe,
  FaBoxOpen,
  FaSearch,
} from "react-icons/fa";

import ProductCard from "../components/ProductCard";
import ProductFilters from "../components/ProductFilters";
import AIProductCard from "../components/AIProductCard";

import "../styles/products.css";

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
    category,
    setCategory,
    products = [],
    productsFound,
    aiRecommendations = [],
    aiProductType,
    aiCandidatesFound,
    loading,
    error,
    searchProducts,
  } = useProducts();

  const [searchInput, setSearchInput] = useState(query || "");

  const [activeTab, setActiveTab] = useState("all");
  const [currentPage, setCurrentPage] = useState(1);
  const [filters, setFilters] = useState(DEFAULT_FILTERS);
  const [appliedFilters, setAppliedFilters] = useState(DEFAULT_FILTERS);

  // KEEP SEARCH INPUT IN SYNC WITH CONTEXT QUERY
  useEffect(() => {
    setSearchInput(query || "");
  }, [query]);

  // SEARCH PRODUCTS
  const handleSearch = async (e) => {
    e.preventDefault();

    const searchQuery = searchInput.trim();

    if (!searchQuery || loading) return;

    setCurrentPage(1);
    setActiveTab("all");
    setFilters(DEFAULT_FILTERS);
    setAppliedFilters(DEFAULT_FILTERS);

    await searchProducts(searchQuery, category);
  };

  // DYNAMIC STORE LIST
  const stores = useMemo(() => {
    const storeMap = new Map();

    products.forEach((product) => {
      const store = product.store?.trim();

      if (!store) return;

      const normalizedStore = store.toLowerCase();

      if (!storeMap.has(normalizedStore)) {
        storeMap.set(normalizedStore, store);
      }
    });

    return Array.from(storeMap.values()).sort((a, b) => a.localeCompare(b));
  }, [products]);

  // STORE COUNTS
  const getStoreCount = (store) => {
    if (store === "all") return products.length;

    return products.filter(
      (product) => product.store?.toLowerCase() === store.toLowerCase(),
    ).length;
  };

  // STORE TAB PRODUCTS
  const storeProducts = useMemo(() => {
    if (activeTab === "all") return products;

    return products.filter(
      (product) => product.store?.toLowerCase() === activeTab.toLowerCase(),
    );
  }, [products, activeTab]);

  // FILTER PRODUCTS
  const visibleProducts = useMemo(() => {
    let result = [...storeProducts];

    if (appliedFilters.store !== "all") {
      result = result.filter(
        (product) =>
          product.store?.toLowerCase() === appliedFilters.store.toLowerCase(),
      );
    }

    if (appliedFilters.minPrice !== "") {
      result = result.filter(
        (product) => Number(product.price) >= Number(appliedFilters.minPrice),
      );
    }

    if (appliedFilters.maxPrice !== "") {
      result = result.filter(
        (product) => Number(product.price) <= Number(appliedFilters.maxPrice),
      );
    }

    if (appliedFilters.rating !== "") {
      result = result.filter(
        (product) => Number(product.rating) >= Number(appliedFilters.rating),
      );
    }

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
  }, [storeProducts, appliedFilters]);

  // PAGINATION
  const totalPages = Math.ceil(visibleProducts.length / PRODUCTS_PER_PAGE);

  const startIndex = (currentPage - 1) * PRODUCTS_PER_PAGE;

  const paginatedProducts = visibleProducts.slice(
    startIndex,
    startIndex + PRODUCTS_PER_PAGE,
  );

  // RESET PAGE WHEN TAB, QUERY OR FILTERS CHANGE
  useEffect(() => {
    setCurrentPage(1);
  }, [activeTab, query, appliedFilters]);

  // TAB CHANGE
  const handleTabChange = (tab) => {
    setActiveTab(tab);

    setFilters((previous) => ({
      ...previous,
      store: "all",
    }));

    setAppliedFilters((previous) => ({
      ...previous,
      store: "all",
    }));
  };

  // APPLY FILTERS
  const handleApplyFilters = () => {
    setAppliedFilters({ ...filters });
    setCurrentPage(1);
  };

  // RESET FILTERS
  const handleResetFilters = () => {
    setFilters(DEFAULT_FILTERS);
    setAppliedFilters(DEFAULT_FILTERS);
    setCurrentPage(1);
  };

  // PAGE CHANGE
  const handlePageChange = (page) => {
    if (page < 1 || page > totalPages) return;

    setCurrentPage(page);

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  // SECTION TITLE
  const getSectionTitle = () => {
    if (activeTab === "all") return "Products Across All Stores";

    return `${activeTab} Products`;
  };

  // ACTIVE FILTER CHECK
  const hasActiveFilters =
    appliedFilters.store !== "all" ||
    appliedFilters.minPrice !== "" ||
    appliedFilters.maxPrice !== "" ||
    appliedFilters.rating !== "" ||
    appliedFilters.sort !== "";

  return (
    <main className="products-page">
      {/* PAGE HEADER */}
      <section className="products-header border-bottom">
        <div className="container py-4 py-lg-5">
          <div className="row align-items-center g-4">
            <div className="col-lg-8">
              <span className="products-eyebrow d-inline-flex align-items-center gap-2">
                <FaGlobe />
                MULTI-STORE PRICE COMPARISON
              </span>

              <h1 className="products-heading fw-bold mt-3 mb-2">
                {query ? (
                  <>
                    Results for <span>"{query}"</span>
                  </>
                ) : (
                  "Explore Products"
                )}
              </h1>

              <p className="products-subtitle mb-0">
                Compare prices, ratings and sellers from different online stores
                — all in one place.
              </p>

              {/* PRODUCT SEARCH BAR */}
              <form
                onSubmit={handleSearch}
                className="products-search-form mt-4  existing-search-class"
              >
                <div className="input-group">
                  <span className="input-group-text">
                    <FaSearch />
                  </span>

                  <select
                    className="form-select category-select"
                    value={category}
                    onChange={(e) => setCategory(e.target.value)}
                    aria-label="Select product category"
                    style={{ maxWidth: "145px" }}
                  >
                    <option value="electronics">Electronics</option>
                    <option value="clothing">Clothing</option>
                  </select>

                  <input
                    type="search"
                    className="form-control"
                    placeholder="Search products, brands or models..."
                    value={searchInput}
                    required
                    onChange={(e) => setSearchInput(e.target.value)}
                    aria-label="Search products"
                  />

                  <button
                    type="submit"
                    className="btn products-search-button"
                    disabled={loading || !searchInput.trim()}
                  >
                    {loading ? (
                      <>
                        <span
                          className="spinner-border spinner-border-sm me-2"
                          aria-hidden="true"
                        />
                        Searching
                      </>
                    ) : (
                      <>
                        <FaSearch className="me-2" />
                        Search
                      </>
                    )}
                  </button>
                </div>
              </form>
            </div>

            <div className="col-lg-4 text-lg-end">
              {!loading && (
                <div className="products-count d-inline-flex align-items-center gap-3">
                  <div className="products-count-icon">
                    <FaBoxOpen />
                  </div>

                  <div className="text-start">
                    <h5 className="fw-bold mb-0">
                      {productsFound ?? products.length}
                    </h5>
                    <small className="text-secondary">Products found</small>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </section>

      {/* MAIN CONTENT */}
      <section className="products-content py-4 py-lg-5">
        <div className="container">
          {/* AI RECOMMENDATIONS */}
          {!loading && !error && query && aiRecommendations.length > 0 && (
            <section className="products-ai-section mb-5 pb-4">
              <div className="d-flex flex-column flex-lg-row justify-content-between align-items-lg-end gap-3 mb-4">
                <div>
                  <span className="badge ai-powered-badge px-3 py-2 mb-3">
                    <FaRobot className="me-2" />
                    AI POWERED
                  </span>

                  <h2 className="fw-bold products-section-heading mb-2">
                    Smart Recommendations
                  </h2>

                  <p className="text-secondary mb-0">
                    Top matches based on price, rating, reviews and
                    availability.
                  </p>
                </div>

                <div className="products-ai-info">
                  {aiProductType && (
                    <div className="fw-semibold mb-1">{aiProductType}</div>
                  )}

                  <small className="text-secondary">
                    {aiCandidatesFound} relevant products analyzed
                  </small>
                </div>
              </div>

              <div className="row g-4">
                {aiRecommendations.slice(0, 4).map((product, index) => (
                  <AIProductCard
                    key={product.product_url || `ai-recommendation-${index}`}
                    product={product}
                    rank={index + 1}
                  />
                ))}
              </div>
            </section>
          )}

          {/* STORE NAVIGATION AND FILTERS */}
          <div className="products-toolbar mb-4">
            <div className="d-flex flex-column flex-lg-row justify-content-between align-items-lg-center gap-3">
              <div>
                <h4 className="fw-bold mb-1 products-section-heading">
                  Shop Across Stores
                </h4>

                <p className="text-secondary small mb-0">
                  Browse available products from each store.
                </p>
              </div>

              <button
                type="button"
                className="btn products-filter-button align-self-start align-self-lg-center"
                data-bs-toggle="offcanvas"
                data-bs-target="#productFilters"
                aria-controls="productFilters"
              >
                <FaFilter className="me-2" />
                Filters
                {hasActiveFilters && (
                  <span className="products-filter-indicator"></span>
                )}
              </button>
            </div>

            {/* STORE TABS */}
            <div className="products-store-tabs d-flex gap-2 mt-4 pb-2">
              <button
                type="button"
                onClick={() => handleTabChange("all")}
                className={`btn products-store-tab ${
                  activeTab === "all" ? "active" : ""
                }`}
              >
                <FaStore className="me-2" />
                All Stores
                <span className="products-tab-count">
                  {getStoreCount("all")}
                </span>
              </button>

              {stores.map((store) => (
                <button
                  type="button"
                  key={store}
                  onClick={() => handleTabChange(store)}
                  className={`btn products-store-tab ${
                    activeTab.toLowerCase() === store.toLowerCase()
                      ? "active"
                      : ""
                  }`}
                >
                  {store}

                  <span className="products-tab-count">
                    {getStoreCount(store)}
                  </span>
                </button>
              ))}
            </div>
          </div>

          {/* LOADING */}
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
                Comparing available products and prices.
              </p>

              {query && (
                <span className="searching-query">Searching for "{query}"</span>
              )}
            </div>
          )}

          {/* ERROR */}
          {!loading && error && (
            <div className="alert alert-danger rounded-3" role="alert">
              {error}
            </div>
          )}

          {/* PRODUCT RESULTS */}
          {!loading && !error && visibleProducts.length > 0 && (
            <>
              <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-end gap-2 mb-4">
                <div>
                  <h3 className="fw-bold products-section-heading mb-1">
                    {getSectionTitle()}
                  </h3>

                  <p className="text-secondary small mb-0">
                    Showing {visibleProducts.length} available products
                  </p>
                </div>

                {totalPages > 1 && (
                  <small className="products-page-count">
                    Page {currentPage} of {totalPages}
                  </small>
                )}
              </div>

              <div className="row g-3 g-lg-4">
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

              {/* PAGINATION */}
              {totalPages > 1 && (
                <nav className="mt-5" aria-label="Product pagination">
                  <ul className="pagination products-pagination justify-content-center flex-wrap gap-1">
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

                    {Array.from({ length: totalPages }, (_, index) => {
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
                    })}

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

          {/* NO RESULTS */}
          {!loading && !error && visibleProducts.length === 0 && (
            <div className="products-empty-state text-center py-5 px-3">
              <div className="products-empty-icon mx-auto mb-4">
                {query ? <FaSearch /> : <FaStore />}
              </div>

              <h5 className="fw-bold mb-2">No products found</h5>

              <p className="text-secondary mb-3 mx-auto">
                No products are available for this store or the selected
                filters. Try another store or adjust your filters.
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

      {/* FILTER OFFCANVAS */}
      <ProductFilters
        filters={filters}
        setFilters={setFilters}
        onApply={handleApplyFilters}
        onReset={handleResetFilters}
        stores={stores}
      />
    </main>
  );
}

export default Products;
