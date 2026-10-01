function Preloader({ isVisible }) {
  return (
    <div
      className={`site-preloader ${!isVisible ? "site-preloader-hide" : ""}`}
    >
      <div className="preloader-content text-center">
        {/* LARGE LOTTIE ANIMATION */}

        <div className="preloader-animation">
          <iframe
            src="https://lottie.host/embed/6992ef5e-6db1-49dc-aa5e-749e618e646e/sliUlNNMk3.json"
            title="PriceWise Loading"
            className="preloader-lottie"
          ></iframe>
        </div>

        {/* LOGO + BRAND NAME */}

        <div className="preloader-brand-wrapper">
          <img
            src="favicon.png"
            alt="PriceWise Logo"
            className="preloader-logo"
          />

          <h1 className="preloader-brand mb-0">
            Price<span>Wise</span>
          </h1>
        </div>

        {/* TAGLINE */}

        <p className="preloader-text mt-3 mb-0">
          Compare Smarter. Shop Better.
        </p>

        {/* LOADING DOTS */}

        <div className="preloader-dots mt-4">
          <span></span>
          <span></span>
          <span></span>
        </div>
      </div>
    </div>
  );
}

export default Preloader;
