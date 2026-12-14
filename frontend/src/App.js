import { Suspense, lazy, useCallback, useState } from "react";
import "./App.css";
import "./styles/charts.css";
import Navbar from "./components/Navbar";
import SearchBar from "./components/SearchBar";
import ToastHost from "./components/Toast";
import AIAssistant from "./components/AIAssistant";
import LoadingState from "./components/LoadingState";
import useLocalStorage from "./hooks/useLocalStorage";

const DEFAULT_SYMBOL = "TCS.NS";
const HomePage = lazy(() => import("./pages/HomePage"));
const LoginPage = lazy(() => import("./pages/LoginPage"));
const DashboardPage = lazy(() => import("./pages/DashboardPage"));
const MarketsPage = lazy(() => import("./pages/MarketsPage"));
const ComparePage = lazy(() => import("./pages/ComparePage"));
const PortfolioPage = lazy(() => import("./pages/PortfolioPage"));
const NewsPage = lazy(() => import("./pages/NewsPage"));
const AnalyticsPage = lazy(() => import("./pages/AnalyticsPage"));
const SettingsPage = lazy(() => import("./pages/SettingsPage"));

/**
 * Application shell: navigation, global search, lightweight state-based
 * routing (no extra dependency), recent-search persistence.
 * "home" (public landing) is the default route; "login" is a UI-only
 * preview. All dashboard routes are public — no account is required.
 */
function App() {
  const [route, setRoute] = useState("home");
  const [symbol, setSymbol] = useState(DEFAULT_SYMBOL);
  const [recents, setRecents] = useLocalStorage("mat_recents", []);
  const [compareSymbols, setCompareSymbols] = useLocalStorage(
    "mat_compare",
    ["TCS.NS", "INFY.NS", "RELIANCE.NS"]
  );

  const openSymbol = useCallback(
    (sym) => {
      setSymbol(sym);
      setRecents((prev) => [sym, ...prev.filter((s) => s !== sym)].slice(0, 8));
      setRoute("dashboard");
    },
    [setRecents]
  );

  const isPublicPage = route === "home" || route === "login";

  return (
    <div className="app">
      <Navbar route={route} onNavigate={setRoute}>
        {isPublicPage ? null : <SearchBar onSelect={openSymbol} recents={recents} />}
      </Navbar>

      <main className="main" id="main">
        <Suspense fallback={<LoadingState label="Loading view…" />}>
          {route === "home" && (
            <HomePage
              onExplore={() => setRoute("dashboard")}
              onLogin={() => setRoute("login")}
              onOpen={openSymbol}
            />
          )}
          {route === "login" && (
            <LoginPage
              onBack={() => setRoute("home")}
              onExplore={() => setRoute("dashboard")}
            />
          )}
          {route === "dashboard" && <DashboardPage symbol={symbol} />}
          {route === "markets" && <MarketsPage onOpen={openSymbol} />}
          {route === "compare" && (
            <ComparePage
              symbols={compareSymbols}
              setSymbols={setCompareSymbols}
              onOpen={openSymbol}
            />
          )}
          {route === "portfolio" && <PortfolioPage />}
          {route === "news" && <NewsPage />}
          {route === "analytics" && <AnalyticsPage symbol={symbol} />}
          {route === "settings" && <SettingsPage />}
        </Suspense>
      </main>

      <footer className="footer">
        <p>
          AI-generated market analysis for informational purposes only. Not
          financial advice. · Market data by Yahoo Finance.
        </p>
        <p className="footer-credit">
          Built &amp; Developed by{" "}
          <a href="https://www.linkedin.com/in/ragulg07" target="_blank" rel="noopener noreferrer">
            RAGUL G
          </a>
          <span> · © 2026 RAGUL G. All rights reserved.</span>
        </p>
      </footer>

      <ToastHost />
      {!isPublicPage && <AIAssistant stock={symbol} />}
    </div>
  );
}

export default App;
