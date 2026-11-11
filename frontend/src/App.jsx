import { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, useLocation } from "react-router-dom";

import Home from "./pages/Home";
import Products from "./pages/Products";
import NotFound from "./pages/NotFound";
import AuthPage from "./pages/AuthPage";

import Navbar from "./components/Navbar";
import Footer from "./components/Footer";
import Preloader from "./components/Preloader";
import ScrollToSection from "./components/ScrollToSection";

function AppLayout() {
  const [showPreloader, setShowPreloader] = useState(true);
  const [removePreloader, setRemovePreloader] = useState(false);

  const location = useLocation();

  // Hide Navbar and Footer on authentication pages
  const isAuthPage =
    location.pathname === "/login" || location.pathname === "/register";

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
    <>
      {!removePreloader && <Preloader isVisible={showPreloader} />}

      <ScrollToSection />

      {!isAuthPage && <Navbar />}

      <Routes>
        <Route path="/" element={<Home />} />

        <Route path="/products" element={<Products />} />

        <Route path="/login" element={<AuthPage />} />

        <Route path="/register" element={<AuthPage />} />

        <Route path="*" element={<NotFound />} />
      </Routes>

      {!isAuthPage && <Footer />}
    </>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AppLayout />
    </BrowserRouter>
  );
}

export default App;
