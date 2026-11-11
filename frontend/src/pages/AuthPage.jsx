import React, { useState } from "react";
import { Link } from "react-router-dom";
import {
  FaEnvelope,
  FaLock,
  FaUser,
  FaEye,
  FaEyeSlash,
  FaArrowRight,
  FaShoppingBag,
} from "react-icons/fa";

import "../styles/AuthPage.css";

function AuthPage() {
  const [isLogin, setIsLogin] = useState(true);
  const [showPassword, setShowPassword] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();

    // Connect authentication API here.
  };

  const switchMode = (loginMode) => {
    setIsLogin(loginMode);
    setShowPassword(false);
  };

  return (
    <div className="auth-page container-fluid p-0">
      <div className="row g-0 min-vh-100">
        {/* Left Section */}
        <div className="col-lg-6 auth-image-section d-flex flex-column justify-content-center position-relative">
          <Link
            to="/"
            className="auth-image-logo d-flex align-items-center gap-2 text-decoration-none"
          >
            <img src="/favicon.png" alt="PriceWise" />
            <span>PriceWise</span>
          </Link>

          <img
            src="/images/auth-image.jpg"
            alt="PriceWise shopping"
            className="auth-side-image"
          />

          <div className="auth-image-content position-relative text-start">
            <span className="auth-image-eyebrow">SHOPPING, MADE CLEARER</span>

            <h1 className="fw-bold mt-3 mb-3">
              Spend wisely.
              <br />
              <span>Feel good about it.</span>
            </h1>

            <p className="mb-3">
              Compare products, explore different stores, and make smarter
              shopping decisions with PriceWise.
            </p>

            <div className="auth-testimonial mt-4 text-start">
              "PriceWise makes comparing products and finding better value
              easier."
              <small className="d-block mt-3">
                PriceWise shopping experience
              </small>
            </div>
          </div>

          <div className="auth-image-footer">
            © {new Date().getFullYear()} PriceWise. All rights reserved.
          </div>
        </div>

        {/* Right Section */}
        <div className="col-lg-6 auth-form-section d-flex align-items-center justify-content-center">
          <div className="auth-form-wrapper w-100">
            {/* Heading */}
            <div className="auth-welcome">
              <span className="auth-eyebrow d-flex align-items-center gap-2">
                <span></span>
                YOUR PRICEWISE ACCOUNT
              </span>

              <h2 className="mt-3 mb-2 fw-normal">
                {isLogin ? "Welcome back" : "Create your account"}
              </h2>

              <p className="mb-0">
                {isLogin
                  ? "Sign in to pick up right where your smarter shopping left off."
                  : "Join PriceWise and start making smarter shopping decisions."}
              </p>
            </div>

            {/* Tabs */}
            <div className="auth-tabs d-flex gap-2 mt-4 mb-4">
              <button
                type="button"
                className={`flex-fill ${isLogin ? "active" : ""}`}
                onClick={() => switchMode(true)}
              >
                Sign in
              </button>

              <button
                type="button"
                className={`flex-fill ${!isLogin ? "active" : ""}`}
                onClick={() => switchMode(false)}
              >
                Create account
              </button>
            </div>

            {/* Form */}
            <form onSubmit={handleSubmit}>
              {!isLogin && (
                <div className="auth-field mb-3">
                  <label className="form-label">Full name</label>

                  <div className="auth-input-wrapper d-flex align-items-center gap-3">
                    <FaUser />

                    <input
                      type="text"
                      className="form-control"
                      placeholder="Enter your full name"
                      required
                    />
                  </div>
                </div>
              )}

              <div className="auth-field mb-3">
                <label className="form-label">Email address</label>

                <div className="auth-input-wrapper d-flex align-items-center gap-3">
                  <FaEnvelope />

                  <input
                    type="email"
                    className="form-control"
                    placeholder="you@example.com"
                    required
                  />
                </div>
              </div>

              <div className="auth-field mb-3">
                <label className="form-label">Password</label>

                <div className="auth-input-wrapper d-flex align-items-center gap-3">
                  <FaLock />

                  <input
                    type={showPassword ? "text" : "password"}
                    className="form-control"
                    placeholder="Enter your password"
                    required
                    minLength={6}
                  />

                  <button
                    type="button"
                    className="auth-password-toggle"
                    onClick={() => setShowPassword(!showPassword)}
                    aria-label="Toggle password visibility"
                  >
                    {showPassword ? <FaEyeSlash /> : <FaEye />}
                  </button>
                </div>
              </div>

              {!isLogin && (
                <div className="auth-field mb-3">
                  <label className="form-label">Confirm password</label>

                  <div className="auth-input-wrapper d-flex align-items-center gap-3">
                    <FaLock />

                    <input
                      type="password"
                      className="form-control"
                      placeholder="Confirm your password"
                      required
                      minLength={6}
                    />
                  </div>
                </div>
              )}

              {/* Login Options */}
              {isLogin && (
                <div className="auth-options d-flex justify-content-between align-items-center mt-3 mb-4">
                  <label className="auth-remember d-flex align-items-center gap-2">
                    <input type="checkbox" />
                    Keep me signed in
                  </label>

                  <Link to="/forgot-password">Forgot password?</Link>
                </div>
              )}

              {/* Submit */}
              <button
                type="submit"
                className="auth-submit-btn w-100 d-flex align-items-center justify-content-center gap-3"
              >
                {isLogin ? "Sign in" : "Create account"}
                <FaArrowRight />
              </button>
            </form>

            {/* Bottom */}
            <div className="auth-divider d-flex align-items-center gap-3 my-4">
              <span>A better way to shop</span>
            </div>

            <div className="auth-benefit d-flex align-items-center justify-content-center gap-2 text-center">
              <FaShoppingBag />
              <span>Compare products and prices across multiple stores.</span>
            </div>

            <Link to="/" className="auth-home-link d-block text-center mt-4">
              Return to PriceWise home
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}

export default AuthPage;
