import { useState } from "react";
import "../styles/home-login.css";

const PREVIEW_NOTICE =
  "Authentication Coming Soon — this is a UI preview only. No account is " +
  "created, and no credentials are collected, stored, or sent anywhere.";

/**
 * Login page — DESIGN PREVIEW ONLY.
 *
 * There is deliberately no authentication here: no Auth0 login request, no
 * token, no password storage, and no fake successful sign-in. The inputs are
 * uncontrolled and their values are never read, so nothing typed on this
 * page can be collected or transmitted. Every action simply displays the
 * preview notice, or navigates away (Back to home / Explore Dashboard).
 */
export default function LoginPage({ onBack, onExplore }) {
  const [showNotice, setShowNotice] = useState(false);

  const previewOnly = (e) => {
    e.preventDefault();
    setShowNotice(true);
  };

  return (
    <div className="login-page">
      <section className="auth-panel login-panel" aria-labelledby="login-title">
        <span className="auth-mark" aria-hidden="true">
          ◈
        </span>
        <p className="auth-eyebrow">Market AI Tracker</p>
        <h1 id="login-title">Sign in</h1>

        <p className="login-badge" role="status">
          Authentication Coming Soon
        </p>
        <p className="auth-description">
          This page is a design preview of the future sign-in screen. It does
          not sign you in — but you can explore the full public dashboard
          right now, no account required.
        </p>

        {showNotice && (
          <p className="login-notice" role="status" aria-live="polite">
            {PREVIEW_NOTICE}
          </p>
        )}

        <form className="login-form" onSubmit={previewOnly} noValidate>
          <label htmlFor="login-email">
            Email
            <input
              id="login-email"
              name="email"
              type="email"
              placeholder="you@example.com"
              autoComplete="off"
            />
          </label>
          <label htmlFor="login-password">
            Password
            <input
              id="login-password"
              name="password"
              type="password"
              placeholder="Your password"
              autoComplete="off"
            />
          </label>
          <button type="submit" className="btn btn-primary">
            Sign in
          </button>
        </form>

        <div className="login-alt-actions">
          <button
            type="button"
            className="btn btn-ghost btn-small"
            onClick={() => setShowNotice(true)}
          >
            Create account
          </button>
          <button
            type="button"
            className="btn btn-ghost btn-small"
            onClick={() => setShowNotice(true)}
          >
            Forgot password
          </button>
        </div>

        <div className="login-nav-actions">
          <button
            type="button"
            className="btn btn-ghost btn-small"
            onClick={onBack}
          >
            ← Back to homepage
          </button>
          <button
            type="button"
            className="btn btn-primary btn-small"
            onClick={onExplore}
          >
            Explore Dashboard
          </button>
        </div>

        <p className="auth-provider-note">
          Authentication is not available yet. This preview collects nothing.
        </p>
      </section>
    </div>
  );
}
