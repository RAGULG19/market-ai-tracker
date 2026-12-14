import { useEffect, useRef, useState } from "react";
import api from "../services/api";
import useLocalStorage from "../hooks/useLocalStorage";

const SUGGESTIONS = [
  "What is Market AI Tracker?",
  "How does stock prediction work?",
  "Why is this stock showing BUY?",
  "Explain RSI in simple terms",
  "What does the AI prediction mean?",
  "Indha stock-ku risk enna?",
  "Explain this stock in Tamil",
];

const LANGUAGES = [
  ["auto", "Auto"],
  ["en", "English"],
  ["ta", "தமிழ்"],
  ["tanglish", "Tanglish"],
  ["hi", "हिन्दी"],
];

export default function AIAssistant({ stock }) {
  const [open, setOpen] = useState(false);
  const [language, setLanguage] = useState(() => {
    try { return window.sessionStorage.getItem("mat_ai_language") || "auto"; }
    catch (_error) { return "auto"; }
  });
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [contextStock, setContextStock] = useState(stock || null);
  const [portfolio] = useLocalStorage("mat_portfolio", []);
  const endRef = useRef(null);

  useEffect(() => {
    setContextStock(stock || null);
  }, [stock]);

  useEffect(() => {
    if (endRef.current?.scrollIntoView) {
      endRef.current.scrollIntoView({ behavior: "smooth", block: "end" });
    }
  }, [messages, loading, open]);

  const chooseLanguage = (value) => {
    setLanguage(value);
    try { window.sessionStorage.setItem("mat_ai_language", value); }
    catch (_error) { /* session storage may be unavailable */ }
  };

  const send = async (text = draft) => {
    const message = text.trim();
    if (!message || loading) return;
    const nextMessages = [...messages, { role: "user", content: message }];
    const asksPortfolio = /portfolio|holding|my stocks|my investment|my returns|my pnl|my p\/l|profit loss|profit\/loss/i.test(message);
    setMessages(nextMessages);
    setDraft("");
    setError("");
    setLoading(true);
    try {
      const response = await api.aiChat({
        message,
        language,
        stock: contextStock || stock || null,
        conversation: messages.slice(-8),
        portfolio: asksPortfolio ? portfolio.slice(0, 30) : [],
      });
      setMessages((current) => [
        ...current,
        { role: "assistant", content: response.reply, dataUsed: response.data_used || [] },
      ]);
      if (response.context_stock) setContextStock(response.context_stock);
    } catch (requestError) {
      const messageText = requestError.status === 503
        ? "The assistant is temporarily unavailable. Please try again in a moment."
        : requestError.status === 404
        ? requestError.message || "The assistant endpoint was not found on the server. Check the API URL in Settings."
        : requestError.message || "Sorry, I couldn't process that right now. Please try again.";
      setError(messageText);
    } finally {
      setLoading(false);
    }
  };

  const clear = () => {
    setMessages([]);
    setError("");
    setDraft("");
    setContextStock(stock || null);
  };

  return (
    <div className="ai-assistant-root">
      {open && (
        <section className="ai-panel" aria-label="Market AI Assistant">
          <header className="ai-panel-head">
            <div className="ai-brand">
              <span className="ai-avatar" aria-hidden="true">✦</span>
              <div>
                <strong>Market Intelligence</strong>
                <span className="ai-status"><i /> Research assistant</span>
              </div>
            </div>
            <div className="ai-head-actions">
              <button type="button" className="ai-icon-button" onClick={clear} aria-label="Clear conversation" title="Clear conversation">↺</button>
              <button type="button" className="ai-icon-button" onClick={() => setOpen(false)} aria-label="Close assistant">×</button>
            </div>
          </header>

          <div className="ai-context-bar">
            <span className="ai-context-pulse" />
            {stock ? <>Following <b>{stock}</b></> : "Ask about markets or indicators"}
            <label className="ai-language">
              <span className="visually-hidden">Response language</span>
              <select value={language} onChange={(event) => chooseLanguage(event.target.value)}>
                {LANGUAGES.map(([value, label]) => <option value={value} key={value}>{label}</option>)}
              </select>
            </label>
          </div>

          <div className="ai-messages" role="log" aria-live="polite" aria-relevant="additions">
            {messages.length === 0 ? (
              <div className="ai-welcome">
                <span className="ai-welcome-orbit" aria-hidden="true">✦</span>
                <p className="ai-eyebrow">Your market copilot</p>
                <h2>What would you like to understand?</h2>
                <p>Ask about a signal, indicator, forecast, or market concept.</p>
                <div className="ai-suggestions">
                  {SUGGESTIONS.map((suggestion) => (
                    <button type="button" key={suggestion} onClick={() => send(suggestion)} disabled={loading}>
                      {suggestion}<span aria-hidden="true">↗</span>
                    </button>
                  ))}
                </div>
              </div>
            ) : messages.map((item, index) => (
              <div className={`ai-message ${item.role}`} key={`${index}-${item.role}`}>
                {item.role === "assistant" && <span className="ai-message-avatar" aria-hidden="true">✦</span>}
                <div className="ai-bubble">
                  <p>{item.content}</p>
                  {item.dataUsed?.length > 0 && (
                    <span className="ai-data-note">
                      {item.dataUsed.includes("offline_knowledge_base")
                        ? "Offline knowledge base"
                        : `Application data · ${item.dataUsed.join(", ")}`}
                    </span>
                  )}
                </div>
              </div>
            ))}
            {loading && <div className="ai-message assistant"><span className="ai-message-avatar" aria-hidden="true">✦</span><div className="ai-bubble ai-typing" aria-label="Assistant is thinking"><i /><i /><i /></div></div>}
            {error && <p className="ai-error" role="alert">{error}</p>}
            <div ref={endRef} />
          </div>

          <form className="ai-compose" onSubmit={(event) => { event.preventDefault(); send(); }}>
            <textarea
              aria-label="Message the market assistant"
              placeholder="Ask about a stock, signal, or concept…"
              value={draft}
              maxLength={2000}
              rows={1}
              onChange={(event) => setDraft(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  send();
                }
              }}
              disabled={loading}
            />
            <button type="submit" className="ai-send" aria-label="Send message" disabled={loading || !draft.trim()}>↑</button>
          </form>
          <p className="ai-disclaimer">Research context only · Model outputs are uncertain, not financial advice</p>
        </section>
      )}
      <button
        type="button"
        className={`ai-launcher ${open ? "active" : ""}`}
        onClick={() => setOpen((value) => !value)}
        aria-label={open ? "Close market assistant" : "Open market assistant"}
        aria-expanded={open}
      >
        <span className="ai-launcher-icon" aria-hidden="true">{open ? "×" : "✦"}</span>
        {!open && <span className="ai-launcher-label">Ask AI</span>}
      </button>
    </div>
  );
}
