import { createContext, useContext, useState } from "react";

const CompareContext = createContext();

export function CompareProvider({ children }) {
  const [compareProducts, setCompareProducts] = useState([]);

  const addToCompare = (product) => {
    setCompareProducts((prev) => {
      // Prevent duplicate products
      if (prev.some((item) => item.id === product.id)) {
        return prev;
      }

      // Maximum 3 products
      if (prev.length >= 3) {
        return prev;
      }

      return [...prev, product];
    });
  };

  const removeFromCompare = (productId) => {
    setCompareProducts((prev) =>
      prev.filter((product) => product.id !== productId),
    );
  };

  const isInCompare = (productId) => {
    return compareProducts.some((product) => product.id === productId);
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
        isInCompare,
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
