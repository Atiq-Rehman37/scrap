import { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, useLocation } from "react-router-dom";

import { AuthProvider } from "./context/AuthContext";
import { FavoritesProvider } from "./context/FavoritesContext";
import { CompareProvider } from "./context/CompareContext";

import Home from "./pages/Home";
import Products from "./pages/Products";
import NotFound from "./pages/NotFound";
import AuthPage from "./pages/AuthPage";
import Favorites from "./pages/Favorites";
import Compare from "./pages/Compare";

import Navbar from "./components/Navbar";
import Footer from "./components/Footer";
import Preloader from "./components/Preloader";
import ScrollToSection from "./components/ScrollToSection";
import CompareBar from "./components/CompareBar";
import ScrollToTop from "./components/ScrollToTop";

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
      <ScrollToTop />
      {!removePreloader && <Preloader isVisible={showPreloader} />}
      <ScrollToSection />

      <ScrollToSection />

      {!isAuthPage && (
        <>
          <Navbar />
          <CompareBar />
        </>
      )}

      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/products" element={<Products />} />
        <Route path="/login" element={<AuthPage />} />
        <Route path="/register" element={<AuthPage />} />
        <Route path="/favorites" element={<Favorites />} />
        <Route path="/compare" element={<Compare />} />
        <Route path="*" element={<NotFound />} />
      </Routes>

      {!isAuthPage && <Footer />}
    </>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <FavoritesProvider>
          <CompareProvider>
            <AppLayout />
          </CompareProvider>
        </FavoritesProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
