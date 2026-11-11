import React from "react";
import { motion } from "framer-motion";

const stores = [
  {
    name: "AliExpress",
    logo: "AliExpress.png",
  },
  {
    name: "Amazon",
    logo: "amazon.png",
  },
  {
    name: "Daraz",
    logo: "daraz.png",
  },
  {
    name: "Banggood",
    logo: "banggood.png",
  },
  {
    name: "PriceOye",
    logo: "priceoye.webp",
  },
  {
    name: "Flipkart",
    logo: "Flipkart.png",
  },
  {
    name: "Joom",
    logo: "joomlogo.png",
  },
  {
    name: "LAAM",
    logo: "LAAM.png",
  },
  {
    name: "Nordstrom",
    logo: "Nordstrom.png",
  },
  {
    name: "Zappos",
    logo: "Zappos.jpg",
  },
];

const StoresSection = () => {
  return (
    <section className="stores-section py-3 bg-light">
      <div className="container py-3">
        {/* Section Heading */}
        <div className="row justify-content-center text-center mb-5">
          <div className="col-lg-9">
            <span className="badge stores-badge px-4 py-2">OUR STORES</span>

            <h2 className="display-6 fw-bold mt-3 stores-title">
              Compare Products Across
              <span className="stores-highlight"> Multiple Stores.</span>
            </h2>

            <p className="text-secondary mt-3 mb-0">
              Search and compare products from multiple online stores in one
              convenient platform.
            </p>
          </div>
        </div>

        {/* Moving Stores */}
        <div className="stores-slider">
          <motion.div
            className="stores-track"
            animate={{
              x: ["0%", "-50%"],
            }}
            transition={{
              duration: 20,
              repeat: Infinity,
              ease: "linear",
            }}
          >
            {/* First Set */}
            {stores.map((store, index) => (
              <StoreCard key={`first-${index}`} store={store} />
            ))}

            {/* Duplicate Set */}
            {stores.map((store, index) => (
              <StoreCard key={`second-${index}`} store={store} />
            ))}
          </motion.div>
        </div>
      </div>
    </section>
  );
};

/* Store Card */

const StoreCard = ({ store }) => {
  return (
    <motion.div
      className="stores-card"
      whileHover={{
        y: -6,
        scale: 1.03,
      }}
      transition={{
        duration: 0.25,
      }}
    >
      <div className="stores-logo">
        <img src={store.logo} alt={`${store.name} logo`} />
      </div>

      <div>
        <h5>{store.name}</h5>

        <p>Compare products</p>
      </div>
    </motion.div>
  );
};

export default StoresSection;
