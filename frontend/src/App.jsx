import { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";

import Home from "./pages/Home";
import Products from "./pages/Products";
import NotFound from "./pages/NotFound";

import Navbar from "./components/Navbar";
import Footer from "./components/Footer";
import Preloader from "./components/Preloader";

function App() {
  const [showPreloader, setShowPreloader] = useState(true);
  const [removePreloader, setRemovePreloader] = useState(false);

  useEffect(() => {
    const hideTimer = setTimeout(() => {
      setShowPreloader(false);
    }, 3000);

    const removeTimer = setTimeout(() => {
      setRemovePreloader(true);
    }, 3000);

    return () => {
      clearTimeout(hideTimer);
      clearTimeout(removeTimer);
    };
  }, []);

  return (
    <BrowserRouter>
      {!removePreloader && <Preloader isVisible={showPreloader} />}

      <Navbar />

      <Routes>
        <Route path="/" element={<Home />} />

        <Route path="/products" element={<Products />} />

        <Route path="*" element={<NotFound />} />
      </Routes>

      <Footer />
    </BrowserRouter>
  );
}

export default App;
