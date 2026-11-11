import { useEffect } from "react";
import { useLocation } from "react-router-dom";

function ScrollToSection() {
  const location = useLocation();

  useEffect(() => {
    if (!location.hash) return;

    const sectionId = location.hash.replace("#", "");

    const scrollToElement = () => {
      const element = document.getElementById(sectionId);

      if (element) {
        element.scrollIntoView({
          behavior: "smooth",
          block: "start",
        });
      }
    };

    // Wait for the new page to render
    const timer = setTimeout(scrollToElement, 100);

    return () => clearTimeout(timer);
  }, [location.pathname, location.hash]);

  return null;
}

export default ScrollToSection;
