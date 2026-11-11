import React from "react";
import { useNavigate } from "react-router-dom";
import { FaArrowRight } from "react-icons/fa";

const CategoriesSection = () => {
  const navigate = useNavigate();

  const categories = [
    {
      title: "Electronics",
      description:
        "Phones, laptops and everyday tech from Pakistan's trusted retailers.",
      image: "herobg.jpg",
      search: "electronics",
    },
    {
      title: "Clothing & Style",
      description:
        "Find your look from local labels and curated fashion stores.",
      image: "pricewise-fashion.jpg",
      search: "clothing",
    },
    {
      title: "Audio & Headphones",
      description: "Headphones and speakers, matched to your budget and needs.",
      image: "pricewise-headphones.jpg",
      search: "home products",
    },
    {
      title: "Computing & Accessories",
      description: "Make the specs and the price make sense before you buy.",
      image: "pricewise-laptop.jpg",
      search: "computing products",
    },
  ];

  const handleCategoryClick = async (query) => {
    await searchProducts(query);
    navigate("/products");
  };

  return (
    <section className="pricewise-categories py-5" id="categories">
      <div className="container">
        {/* Section Heading */}
        <div className="text-center mb-5">
          <span className="category-eyebrow">EXPLORE CATEGORIES</span>

          <h2 className="category-heading mt-2">
            Shop Smarter Across Categories
          </h2>

          <p className="category-subheading mx-auto">
            Explore different product categories and compare prices to find the
            best value for your money.
          </p>
        </div>

        {/* Category Cards */}
        <div className="row g-4">
          {categories.map((category) => (
            <div className="col-12 col-sm-6 col-lg-3" key={category.title}>
              <div className="pricewise-category-card h-100">
                <div className="category-image-wrapper">
                  <img
                    src={category.image}
                    alt={category.title}
                    className="category-image"
                  />
                </div>

                <div className="category-card-content">
                  <h5>{category.title}</h5>

                  <p>{category.description}</p>

                  <button
                    className="category-explore-btn"
                    onClick={() => handleCategoryClick(category.search)}
                  >
                    Explore Category
                    <FaArrowRight />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default CategoriesSection;
