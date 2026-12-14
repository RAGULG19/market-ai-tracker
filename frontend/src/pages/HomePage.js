import { useEffect, useState } from "react";
import api from "../services/api";
import LoadingState from "../components/LoadingState";
import { changeClass, formatPct, formatPrice } from "../services/format";
import "../styles/home-login.css";

const FEATURES = [
  {
    title: "Charts & indicators",
    text: "Candlestick and line charts with RSI, SMA20/SMA50, EMA, MACD, Bollinger Bands, ATR and volume panels.",
  },
  {
    title: "ML forecasts, honestly labelled",
    text: "Time-series-validated model forecasts with MAE, directional accuracy and uncertainty intervals. Estimates, never guaranteed outcomes.",
  },
  {
    title: "Explainable signals",
    text: "BUY / SELL / HOLD signals built from transparent rules, with the supporting and conflicting factors shown.",
  },
  {
    title: "News sentiment",
    text: "Recent headlines for a symbol or the wider market with a simple lexicon-based sentiment label.",
  },
  {
    title: "Compare up to 6 symbols",
    text: "Side-by-side prices, indicators, forecasts and signals for Indian, US, ETF, gold and index instruments.",
  },
  {
    title: "Portfolio tracker",
    text: "Track holdings and estimated value in your browser. No account, no brokerage login, nothing uploaded.",
  },
];

/**
 * Public landing page. Market overview quotes are fetched live from the
 * existing backend (delayed Yahoo Finance data) — nothing is hardcoded.
 */
export default function HomePage({ onExplore, onLogin, onOpen }) {
  const [tiles, setTiles] = useState(null);
  const [overviewError, setOverviewError] = useState(false);

  useEffect(() => {
    let active = true;
    api
      .watchlists()
      .then(async (data) => {
        const popular = (data.watchlists && data.watchlists.popular) || [];
        const picked = popular.slice(0, 6);
        const withQuotes = await Promise.all(
          picked.map(async (item) => {
            try {
              return { ...item, quote: await api.quote(item.symbol) };
            } catch (_e) {
              return { ...item, quote: null };
            }
          })
        );
        if (active) setTiles(withQuotes);
      })
      .catch(() => {
        if (active) setOverviewError(true);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="home">
      <section className="home-hero">
        <p className="auth-eyebrow">Market AI Tracker</p>
        <h1 className="home-title">Market intelligence, explained.</h1>
        <p className="home-subtitle">
          AI-powered stock analytics for Indian and global markets — technical
          indicators, explainable signals, validated ML forecasts and news
          sentiment, in one public dashboard. No account needed to explore.
        </p>
        <div className="home-ctas">
          <button type="button" className="btn btn-primary" onClick={onExplore}>
            Explore Dashboard
          </button>
          <button type="button" className="btn btn-ghost" onClick={onLogin}>
            Log in
          </button>
        </div>
        <p className="chart-note">
          Quotes are delayed market data via Yahoo Finance. Forecasts are
          model estimates, not financial advice or guaranteed outcomes.
        </p>
      </section>

      <section className="card home-overview" aria-label="Market overview">
        <h2 className="card-title">Market overview</h2>
        <p className="chart-note">
          Delayed quotes · Yahoo Finance · Select a symbol to open it in the
          dashboard.
        </p>
        {overviewError ? (
          <p className="empty-state">
            Live overview is temporarily unavailable. You can still open the
            dashboard and search for a symbol.
          </p>
        ) : tiles ? (
          <div className="market-grid">
            {tiles.map((item) => (
              <button
                type="button"
                className="market-tile"
                key={item.symbol}
                onClick={() => onOpen(item.symbol)}
              >
                <span className="tile-sym">{item.symbol}</span>
                <span className="tile-name">{item.name}</span>
                <span className="tile-price">
                  {item.quote
                    ? formatPrice(item.quote.current_price, item.quote.currency)
                    : "—"}
                </span>
                <span
                  className={`tile-change ${changeClass(
                    item.quote && item.quote.change_pct
                  )}`}
                >
                  {item.quote ? formatPct(item.quote.change_pct) : ""}
                </span>
              </button>
            ))}
          </div>
        ) : (
          <LoadingState label="Loading market overview…" />
        )}
      </section>

      <section aria-label="Features">
        <h2 className="home-section-title">What you can do</h2>
        <div className="home-feature-grid">
          {FEATURES.map((f) => (
            <article className="card home-feature" key={f.title}>
              <h3 className="card-title">{f.title}</h3>
              <p className="chart-note">{f.text}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="card home-about" aria-label="About">
        <h2 className="card-title">AI analysis, with its workings shown</h2>
        <p className="chart-note">
          Every signal and forecast in the dashboard shows the indicators,
          validation metrics and uncertainty behind it — including when the
          model is uncertain. The in-dashboard AI assistant can explain
          concepts such as RSI or a forecast in plain language. Market AI
          Tracker is for informational and educational purposes only and is
          not financial advice.
        </p>
        <button type="button" className="btn btn-primary" onClick={onExplore}>
          Explore Dashboard
        </button>
      </section>
    </div>
  );
}
