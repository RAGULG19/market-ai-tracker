import axios from "axios";

/**
 * Single API service layer. All Axios calls go through here so components
 * never hardcode URLs. Base URL resolution order:
 *   1. localStorage override (Settings page — handy for local backend dev)
 *   2. REACT_APP_API_URL env variable (.env.local locally, Vercel in prod)
 *   3. Development default http://127.0.0.1:10000 (npm start without env)
 *   4. Production URL fallback (production builds only)
 */
const PRODUCTION_URL = "https://market-ai-tracker.onrender.com";
const LOCAL_DEV_URL = "http://127.0.0.1:10000";
const configuredApiUrl = process.env.REACT_APP_API_URL;
const TRUSTED_API_ORIGIN = (() => {
  if (!configuredApiUrl) return null;
  try {
    return new URL(configuredApiUrl.trim()).origin;
  } catch (_error) {
    return null;
  }
})();

function resolveBaseUrl() {
  try {
    const override = window.localStorage.getItem("mat_api_url");
    if (override && override.trim()) {
      const cleaned = override.trim().replace(/\/+$/, "");
      try {
        // Ignore a malformed saved override instead of aiming every
        // request at a broken URL.
        new URL(cleaned);
        return cleaned;
      } catch (_error) {
        /* fall through to env/default */
      }
    }
  } catch (e) {
    /* localStorage unavailable */
  }
  const env = process.env.REACT_APP_API_URL;
  if (env) return env.replace(/\/+$/, "");
  // Plain `npm start` (no env anywhere) must talk to the LOCAL backend,
  // never silently to production. Production builds keep the prod fallback.
  return process.env.NODE_ENV === "development" ? LOCAL_DEV_URL : PRODUCTION_URL;
}

export const API_BASE = resolveBaseUrl();

const client = axios.create({ baseURL: API_BASE, timeout: 45000 });

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status || 0;
  }
}

client.interceptors.response.use(
  (response) => response,
  (error) => {
    let message = "Something went wrong while contacting the server.";
    let status = 0;
    if (error.response) {
      status = error.response.status;
      message = status === 401
        ? "Access to the data provider was refused. Please try again."
        : error.response.data && error.response.data.error
        ? error.response.data.error
        :
          status === 404
          ? "The requested data was not found on the server."
          : status === 429
          ? "Rate limited by the data provider. Please wait a moment and retry."
          : `Server error (${status}). Please try again.`;
    } else if (error.code === "ECONNABORTED") {
      message = `The request to ${API_BASE} timed out. Please try again.`;
    } else {
      message = `Backend unreachable at ${API_BASE}. Check your connection or API URL in Settings.`;
    }
    return Promise.reject(new ApiError(message, status));
  }
);

const get = (url, params) => client.get(url, { params }).then((r) => r.data);
const post = (url, body) => client.post(url, body).then((r) => r.data);

/* Small TTL cache so re-visiting a page does not re-hit the backend. */
const cache = new Map();
const pending = new Map();
const cached = (key, ttlMs, fetcher) => {
  const hit = cache.get(key);
  if (hit && Date.now() - hit.t < ttlMs) return Promise.resolve(hit.v);
  if (pending.has(key)) return pending.get(key);
  const request = fetcher().then((v) => {
    cache.set(key, { t: Date.now(), v });
    return v;
  }).finally(() => {
    pending.delete(key);
  });
  pending.set(key, request);
  return request;
};

const cachedGet = (key, ttlMs, url, params) =>
  cached(key, ttlMs, () => get(url, params));

export const api = {
  health: () => get("/health"),
  aiChat: (payload) => post("/ai/chat", payload),
  quote: (symbol) =>
    cachedGet(`quote:${symbol}`, 30000, `/quote/${encodeURIComponent(symbol)}`),
  quoteSummary: (symbol) =>
    cachedGet(
      `quote-summary:${symbol}`,
      30000,
      `/quote-summary/${encodeURIComponent(symbol)}`
    ),
  stock: (symbol) =>
    cachedGet(`stock:${symbol}`, 30000, `/stock/${encodeURIComponent(symbol)}`),
  history: (symbol, range = "1y") =>
    cachedGet(`history:${symbol}:${range}`, 300000, `/history/${encodeURIComponent(symbol)}`, { range }),
  indicators: (symbol, range = "1y") =>
    cachedGet(`indicators:${symbol}:${range}`, 300000, `/indicators/${encodeURIComponent(symbol)}`, { range }),
  predict: (symbol, days = 14) =>
    cachedGet(`predict:${symbol}:${days}`, 1800000, `/predict/${encodeURIComponent(symbol)}`, { days }),
  signal: (symbol) =>
    cachedGet(`signal:${symbol}`, 30000, `/signal/${encodeURIComponent(symbol)}`),
  news: (symbol, limit = 8) =>
    cachedGet(`news:${symbol}:${limit}`, 120000, `/news/${encodeURIComponent(symbol)}`, { limit }),
  marketNews: (query, limit = 12) =>
    cachedGet(`market-news:${query}:${limit}`, 120000, "/news", { q: query, limit }),
  search: (query, limit = 10) =>
    cached(`search:${query}:${limit}`, 60000, () =>
      get("/search", { q: query, limit })
    ),
  watchlists: () => cached("watchlists", 86400000, () => get("/watchlists")),
  compare: (symbols, days = 14) =>
    cachedGet(`compare:${symbols.join(",")}:${days}`, 30000, "/compare", {
      symbols: symbols.join(","),
      days,
    }),
};

export default api;
