import React from "react";
import {
  FaSearch,
  FaExchangeAlt,
  FaLightbulb,
  FaArrowRight,
} from "react-icons/fa";

import {
  VerticalTimeline,
  VerticalTimelineElement,
} from "react-vertical-timeline-component";

import "react-vertical-timeline-component/style.min.css";

function HowItWorks() {
  const steps = [
    {
      number: "01",
      title: "Search Products",
      description:
        "Search for the product you need. PriceWise collects relevant product listings from multiple online stores.",
      icon: <FaSearch />,
    },
    {
      number: "02",
      title: "Compare Options",
      description:
        "Compare prices, ratings, reviews, availability, and seller information to understand your options.",
      icon: <FaExchangeAlt />,
    },
    {
      number: "03",
      title: "Get Smart Recommendations",
      description:
        "Our recommendation system analyzes available product and seller information to help you identify suitable options.",
      icon: <FaLightbulb />,
    },
  ];

  return (
    <section className="pricewise-how-it-works py-5" id="how-it-works">
      <div className="container py-lg-4">
        {/* Section Heading */}
        <div className="row justify-content-center text-center mb-5">
          <div className="col-lg-8">
            <span className="how-it-works-eyebrow">HOW IT WORKS</span>

            <h2 className="how-it-works-title mt-3">
              Three Simple Steps to
              <span> Smarter Shopping</span>
            </h2>

            <p className="how-it-works-subtitle mt-3">
              From searching products to receiving smart recommendations,
              PriceWise makes comparing products easier.
            </p>
          </div>
        </div>

        {/* Timeline */}
        <div className="how-it-works-timeline">
          <VerticalTimeline lineColor="#bce7e3">
            {steps.map((step, index) => (
              <VerticalTimelineElement
                key={step.number}
                className="pricewise-timeline-element"
                contentStyle={{
                  background: "#ffffff",
                  color: "#0B3233",
                }}
                contentArrowStyle={{
                  borderRight: "7px solid #ffffff",
                }}
                date={`STEP ${step.number}`}
                iconStyle={{
                  background: "#016467",
                  color: "#ffffff",
                }}
                icon={step.icon}
              >
                <div className="timeline-card-content">
                  <span className="timeline-step-number">
                    STEP {step.number}
                  </span>

                  <h3>{step.title}</h3>

                  <p>{step.description}</p>

                  {index !== steps.length - 1 && (
                    <div className="timeline-next-label">
                      Next Step <FaArrowRight />
                    </div>
                  )}
                </div>
              </VerticalTimelineElement>
            ))}
          </VerticalTimeline>
        </div>

        {/* Bottom Message */}
        <div className="how-it-works-bottom text-center mt-4">
          <p className="mb-0">
            <FaLightbulb className="me-2" />
            Better information. Smarter decisions.
          </p>
        </div>
      </div>
    </section>
  );
}

export default HowItWorks;
