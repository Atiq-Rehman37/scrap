function ProductFilters({
  filters,
  setFilters,
  onApply,
  onReset,
  stores = [],
}) {
  const handleChange = (e) => {
    const { name, value } = e.target;

    setFilters((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  return (
    <div
      className="offcanvas offcanvas-end"
      tabIndex="-1"
      id="productFilters"
      aria-labelledby="productFiltersLabel"
    >
      {/* HEADER */}

      <div className="offcanvas-header border-bottom">
        <div>
          <h5 className="offcanvas-title fw-bold" id="productFiltersLabel">
            Filter Products
          </h5>

          <small className="text-secondary">
            Refine your comparison results
          </small>
        </div>

        <button
          type="button"
          className="btn-close"
          data-bs-dismiss="offcanvas"
          aria-label="Close"
        ></button>
      </div>

      {/* BODY */}

      <div className="offcanvas-body">
        {/* STORE */}

        <div className="mb-4">
          <label className="form-label fw-semibold">Store</label>

          <select
            className="form-select"
            name="store"
            value={filters.store}
            onChange={handleChange}
          >
            <option value="all">All Stores</option>

            {stores.map((store) => (
              <option key={store} value={store}>
                {store}
              </option>
            ))}
          </select>
        </div>

        {/* PRICE RANGE */}

        <div className="mb-4">
          <label className="form-label fw-semibold">Price Range</label>

          <div className="row g-2">
            <div className="col-6">
              <input
                type="number"
                className="form-control"
                name="minPrice"
                placeholder="Min price"
                min="0"
                value={filters.minPrice}
                onChange={handleChange}
              />
            </div>

            <div className="col-6">
              <input
                type="number"
                className="form-control"
                name="maxPrice"
                placeholder="Max price"
                min="0"
                value={filters.maxPrice}
                onChange={handleChange}
              />
            </div>
          </div>
        </div>

        {/* MINIMUM RATING */}

        <div className="mb-4">
          <label className="form-label fw-semibold">Minimum Rating</label>

          <select
            className="form-select"
            name="rating"
            value={filters.rating}
            onChange={handleChange}
          >
            <option value="">Any Rating</option>
            <option value="3">3.0 & above</option>
            <option value="4">4.0 & above</option>
            <option value="4.5">4.5 & above</option>
          </select>
        </div>

        {/* SORT */}

        <div className="mb-4">
          <label className="form-label fw-semibold">Sort By</label>

          <select
            className="form-select"
            name="sort"
            value={filters.sort}
            onChange={handleChange}
          >
            <option value="">Default</option>
            <option value="price-low">Price: Low to High</option>
            <option value="price-high">Price: High to Low</option>
            <option value="rating-high">Rating: High to Low</option>
            <option value="reviews-high">Most Reviewed</option>
          </select>
        </div>
      </div>

      {/* FOOTER */}

      <div className="border-top p-3">
        <div className="d-flex gap-2">
          <button
            type="button"
            className="btn btn-outline-secondary flex-grow-1"
            onClick={onReset}
          >
            Reset
          </button>

          <button
            type="button"
            className="btn btn-primary flex-grow-1"
            onClick={onApply}
            data-bs-dismiss="offcanvas"
          >
            Apply Filters
          </button>
        </div>
      </div>
    </div>
  );
}

export default ProductFilters;
