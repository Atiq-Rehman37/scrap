function CategoriesSection() {
  return (
    <section className="py-3 bg-white">
      <div className="container py-5">
        {/* Heading */}
        <div className="row align-items-end mb-5">
          <div className="col-lg-7">
            <span className="badge category-badge px-3 py-2">
              EXPLORE PRODUCTS
            </span>

            <h2 className="display-6 fw-bold mt-3 mb-3 category-title">
              Find Products Across
              <span className="category-highlight"> Categories.</span>
            </h2>

            <p className="text-secondary mb-0">
              Explore products across different categories and compare available
              offers from multiple online stores.
            </p>
          </div>
        </div>

        {/* Categories */}
        <div className="row g-4">
          {/* Electronics */}
          <div className="col-md-6">
            <div className="card h-100 border-0 shadow-sm rounded-4 overflow-hidden category-card">
              <div className="category-image-wrapper">
                <img
                  src="Electronics.jpg"
                  alt="Electronics"
                  className="category-image"
                />
              </div>

              <div className="card-body p-4 p-lg-5">
                <h3 className="fw-bold mb-2">Electronics</h3>

                <p className="text-secondary mb-4">
                  Compare laptops, smartphones, headphones and other electronic
                  products across different stores.
                </p>

                <button className="btn category-outline-button">
                  Explore Electronics
                </button>
              </div>
            </div>
          </div>

          {/* Clothing */}
          <div className="col-md-6">
            <div className="card h-100 border-0 shadow-sm rounded-4 overflow-hidden category-card">
              <div className="category-image-wrapper">
                <img
                  src="clothing.jpeg"
                  alt="Clothing"
                  className="category-image"
                />
              </div>

              <div className="card-body p-4 p-lg-5">
                <h3 className="fw-bold mb-2">Clothing</h3>

                <p className="text-secondary mb-4">
                  Discover and compare clothing products from different online
                  stores based on price, ratings and seller data.
                </p>

                <button className="btn category-outline-button">
                  Explore Clothing
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export default CategoriesSection;
