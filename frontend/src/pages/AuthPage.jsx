import React, { useState } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import {
  FaEnvelope,
  FaLock,
  FaUser,
  FaEye,
  FaEyeSlash,
  FaArrowRight,
  FaShoppingBag,
} from "react-icons/fa";

import { useAuth } from "../context/AuthContext";
import "../styles/AuthPage.css";

function AuthPage() {
  const navigate = useNavigate();
  const location = useLocation();

  const { login, register } = useAuth();

  const [isLogin, setIsLogin] = useState(location.pathname === "/login");

  const [showPassword, setShowPassword] = useState(false);

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // =========================
  // FORM SUBMISSION
  // =========================

  const handleSubmit = async (e) => {
    e.preventDefault();

    setError("");

    if (!isLogin && password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    if (password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    try {
      setLoading(true);

      if (isLogin) {
        await login(email, password);
      } else {
        await register(fullName, email, password);
      }

      navigate("/");
    } catch (err) {
      setError(
        err.response?.data?.detail || "Something went wrong. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  };

  // =========================
  // SWITCH LOGIN / REGISTER
  // =========================

  const switchMode = (loginMode) => {
    setIsLogin(loginMode);
    setShowPassword(false);
    setError("");
    setPassword("");
    setConfirmPassword("");

    navigate(loginMode ? "/login" : "/register");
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
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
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
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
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
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                    minLength={8}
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
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      required
                      minLength={8}
                    />
                  </div>
                </div>
              )}

              {/* Error Message */}
              {error && (
                <div className="alert alert-danger py-2 small" role="alert">
                  {error}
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
                disabled={loading}
              >
                {loading
                  ? "Please wait..."
                  : isLogin
                    ? "Sign in"
                    : "Create account"}

                {!loading && <FaArrowRight />}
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
