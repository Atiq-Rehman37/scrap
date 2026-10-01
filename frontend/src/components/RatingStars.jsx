import { FaStar, FaStarHalfAlt } from "react-icons/fa";

function RatingStars({ rating }) {
  const value = Number(rating);

  if (isNaN(value)) {
    return null;
  }

  const fullStars = Math.floor(value);
  const hasHalfStar = value % 1 >= 0.5;

  return (
    <div className="d-flex align-items-center">
      {Array.from({ length: fullStars }).map((_, index) => (
        <FaStar key={`full-${index}`} className="text-warning me-1" size={14} />
      ))}

      {hasHalfStar && <FaStarHalfAlt className="text-warning me-1" size={14} />}
    </div>
  );
}

export default RatingStars;
