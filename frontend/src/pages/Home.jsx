import HeroSection from "../components/HeroSection";
import HowItWorks from "../components/HowItWorks";
import ComparisonSection from "../components/ComparisonSection";
import RecommendationSection from "../components/RecommendationSection";
import CategoriesSection from "../components/CategoriesSection";
import StoresSection from "../components/StoresSection";

function Home() {
  return (
    <main>
      <HeroSection />
      <StoresSection />
      <CategoriesSection />
      <HowItWorks />
      <ComparisonSection />
      <RecommendationSection />
    </main>
  );
}

export default Home;
