import React, { createContext, useContext, useState } from "react";

const CompareContext = createContext(null);

export function CompareProvider({ children }) {
  const [compareProducts, setCompareProducts] = useState([]);

  const addToCompare = (product) => {
    setCompareProducts((previous) => {
      const alreadyAdded = previous.some(
        (item) => item.product_url === product.product_url,
      );

      if (alreadyAdded) {
        return previous;
      }

      if (previous.length >= 4) {
        return previous;
      }

      return [...previous, product];
    });
  };

  const removeFromCompare = (productUrl) => {
    setCompareProducts((previous) =>
      previous.filter((item) => item.product_url !== productUrl),
    );
  };

  const clearCompare = () => {
    setCompareProducts([]);
  };

  return (
    <CompareContext.Provider
      value={{
        compareProducts,
        addToCompare,
        removeFromCompare,
        clearCompare,
      }}
    >
      {children}
    </CompareContext.Provider>
  );
}

export function useCompare() {
  return useContext(CompareContext);
}
