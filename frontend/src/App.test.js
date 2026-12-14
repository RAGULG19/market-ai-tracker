import { fireEvent, render, screen } from "@testing-library/react";
import App from "./App";
import api from "./services/api";

/* Chart libraries are not render-testable in jsdom (and apexcharts uses
   package "exports" subpaths that Jest 27 cannot resolve). */
jest.mock("react-apexcharts", () => () => null);
jest.mock("react-chartjs-2", () => ({ Line: () => null }));

/* Keep tests offline and deterministic: never-resolving API promises.
   The app is public — no authentication mock is needed or used. */
jest.mock("./services/api", () => {
  const pending = () => new Promise(() => {});
  const api = {
    quote: jest.fn(pending),
    quoteSummary: pending,
    stock: pending,
    history: pending,
    indicators: pending,
    predict: pending,
    signal: pending,
    news: pending,
    marketNews: pending,
    watchlists: jest.fn(pending),
    compare: pending,
    aiChat: jest.fn(),
    health: pending,
    search: () => Promise.resolve({ results: [] }),
  };
  return {
    __esModule: true,
    default: api,
    api,
    API_BASE: "http://testserver",
    ApiError: class ApiError extends Error {},
  };
});

const neverResolves = () => new Promise(() => {});

beforeEach(() => {
  api.quote.mockImplementation(neverResolves);
  api.watchlists.mockImplementation(neverResolves);
  api.aiChat.mockImplementation(neverResolves);
});

function goToDashboard() {
  fireEvent.click(screen.getAllByRole("button", { name: "Explore Dashboard" })[0]);
}

test("home renders hero and Explore Dashboard opens the public dashboard", async () => {
  render(<App />);
  expect(
    screen.getByRole("button", { name: /Market AI Tracker/i })
  ).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Dashboard" })).toBeInTheDocument();
  expect(screen.getByRole("navigation")).toBeInTheDocument();
  expect(
    await screen.findByRole("heading", { name: /Market intelligence, explained/i })
  ).toBeInTheDocument();

  goToDashboard();

  expect(screen.getByRole("combobox")).toBeInTheDocument();
  expect(
    await screen.findByText("Loading TCS.NS quote…", {}, { timeout: 5000 })
  ).toBeInTheDocument();
  expect(screen.getByText("Loading market news…")).toBeInTheDocument();
  expect(screen.getByText("Loading TCS.NS price history…")).toBeInTheDocument();
});

test("Markets displays a quote returned as the overview object", async () => {
  api.watchlists.mockResolvedValue({
    watchlists: {
      popular: [{ symbol: "AAPL", name: "Apple Inc." }],
    },
  });
  api.quote.mockResolvedValue({
    symbol: "AAPL",
    current_price: 123.45,
    currency: "USD",
    change_pct: 1.25,
  });

  render(<App />);
  fireEvent.click(screen.getByRole("button", { name: "Markets" }));

  expect((await screen.findAllByText("$123.45")).length).toBeGreaterThan(0);
  expect(screen.getAllByText("+1.25%").length).toBeGreaterThan(0);
  expect(api.quote).toHaveBeenCalledWith("AAPL");
});

test("Portfolio uses the direct quote object for current value", async () => {
  window.localStorage.setItem(
    "mat_portfolio",
    JSON.stringify([{ symbol: "AAPL", quantity: 2, buyPrice: 100 }])
  );
  api.quote.mockResolvedValueOnce({
    symbol: "AAPL",
    name: "Apple Inc.",
    current_price: 123.45,
    currency: "USD",
    change_pct: 1.25,
  });

  render(<App />);
  fireEvent.click(screen.getByRole("button", { name: "Portfolio" }));

  expect(await screen.findByText("Apple Inc.")).toBeInTheDocument();
  expect(screen.getByText("$123.45")).toBeInTheDocument();
  window.localStorage.removeItem("mat_portfolio");
});

test("login page is a UI preview: coming-soon notice, no fake sign-in", async () => {
  render(<App />);

  // Navbar "Log in" CTA (first Log in button in DOM order).
  fireEvent.click(screen.getAllByRole("button", { name: "Log in" })[0]);

  expect(await screen.findByRole("heading", { name: "Sign in" })).toBeInTheDocument();
  expect(await screen.findByText("Authentication Coming Soon")).toBeInTheDocument();
  expect(screen.getByLabelText(/Email/)).toBeInTheDocument();
  expect(screen.getByLabelText(/Password/)).toBeInTheDocument();

  // Create account must not pretend to register or authenticate.
  fireEvent.click(screen.getByRole("button", { name: "Create account" }));
  expect(
    await screen.findByText(/UI preview only/)
  ).toBeInTheDocument();

  // Sign in submit shows the same preview notice — never a success state.
  fireEvent.click(screen.getByRole("button", { name: "Sign in" }));
  expect(screen.getByText(/UI preview only/)).toBeInTheDocument();
  expect(screen.queryByText(/signed in successfully/i)).not.toBeInTheDocument();

  // Back to homepage returns to the public landing page.
  fireEvent.click(screen.getByRole("button", { name: /Back to homepage/i }));
  expect(
    await screen.findByRole("heading", { name: /Market intelligence, explained/i })
  ).toBeInTheDocument();
});

test("assistant works from the public dashboard without any account", async () => {
  api.aiChat.mockResolvedValueOnce({
    reply: "RSI measures recent momentum.",
    language: "en",
    data_used: [],
    tools_used: [],
  });
  render(<App />);
  goToDashboard();
  fireEvent.click(screen.getByRole("button", { name: "Open market assistant" }));
  fireEvent.change(screen.getByRole("textbox", { name: "Message the market assistant" }), {
    target: { value: "Explain RSI" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Send message" }));

  expect(await screen.findByText("RSI measures recent momentum.")).toBeInTheDocument();
  expect(api.aiChat).toHaveBeenCalledWith(expect.objectContaining({
    message: "Explain RSI",
    language: "auto",
    stock: "TCS.NS",
  }));
});
