import { FaSearch, FaExchangeAlt, FaLightbulb } from "react-icons/fa";

import {
  VerticalTimeline,
  VerticalTimelineElement,
} from "react-vertical-timeline-component";

import "react-vertical-timeline-component/style.min.css";

function HowItWorks() {
  return (
    <section className="py-5 bg-light">
      <div className="container py-4">
        {/* Section Heading */}
        <div className="row justify-content-center text-center mb-5">
          <div className="col-lg-7">
            <span className="badge how-it-works-badge px-3 py-2">
              HOW IT WORKS
            </span>

            <h2 className="display-6 fw-bold mt-3 how-it-works-title">
              One Search.
              <span className="how-it-works-highlight"> Multiple Stores.</span>
            </h2>

            <p className="text-secondary mt-3 mb-0">
              Find products from multiple stores, compare important information,
              and make a more informed purchasing decision.
            </p>
          </div>
        </div>

        {/* Timeline */}
        <VerticalTimeline lineColor="#54C8CC">
          {/* Step 1 */}
          <VerticalTimelineElement
            className="vertical-timeline-element"
            contentStyle={{
              background: "#ffffff",
              color: "#0B3233",
              borderRadius: "16px",
              boxShadow: "0 8px 25px rgba(11, 50, 51, 0.08)",
              border: "1px solid rgba(1, 100, 103, 0.08)",
            }}
            contentArrowStyle={{
              borderRight: "7px solid #ffffff",
            }}
            date="Step 01"
            iconStyle={{
              background: "#54C8CC",
              color: "#0B3233",
              boxShadow: "0 0 0 4px rgba(84, 200, 204, 0.2)",
            }}
            icon={<FaSearch />}
          >
            <h3 className="fw-bold mb-3">Search</h3>

            <p className="text-secondary mb-0">
              Search for the product you want and let the system collect
              relevant product information.
            </p>
          </VerticalTimelineElement>

          {/* Step 2 */}
          <VerticalTimelineElement
            className="vertical-timeline-element"
            contentStyle={{
              background: "#ffffff",
              color: "#0B3233",
              borderRadius: "16px",
              boxShadow: "0 8px 25px rgba(11, 50, 51, 0.08)",
              border: "1px solid rgba(1, 100, 103, 0.08)",
            }}
            contentArrowStyle={{
              borderRight: "7px solid #ffffff",
            }}
            date="Step 02"
            iconStyle={{
              background: "#54C8CC",
              color: "#0B3233",
              boxShadow: "0 0 0 4px rgba(84, 200, 204, 0.2)",
            }}
            icon={<FaExchangeAlt />}
          >
            <h3 className="fw-bold mb-3">Compare</h3>

            <p className="text-secondary mb-0">
              Compare prices, ratings, reviews, availability and seller
              information across multiple stores.
            </p>
          </VerticalTimelineElement>

          {/* Step 3 */}
          <VerticalTimelineElement
            className="vertical-timeline-element"
            contentStyle={{
              background: "#ffffff",
              color: "#0B3233",
              borderRadius: "16px",
              boxShadow: "0 8px 25px rgba(11, 50, 51, 0.08)",
              border: "1px solid rgba(1, 100, 103, 0.08)",
            }}
            contentArrowStyle={{
              borderRight: "7px solid #ffffff",
            }}
            date="Step 03"
            iconStyle={{
              background: "#54C8CC",
              color: "#0B3233",
              boxShadow: "0 0 0 4px rgba(84, 200, 204, 0.2)",
            }}
            icon={<FaLightbulb />}
          >
            <h3 className="fw-bold mb-3">Get Recommendation</h3>

            <p className="text-secondary mb-0">
              Our recommendation system analyzes the available product and
              seller data to identify suitable options.
            </p>
          </VerticalTimelineElement>
        </VerticalTimeline>
      </div>
    </section>
  );
}

export default HowItWorks;
