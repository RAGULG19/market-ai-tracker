"""Offline, project-aware knowledge base for the Market AI Assistant.

Free-first and deterministic: no external AI provider, no network calls.
Every entry is verified against the actual project source (pages, Flask
routes, services) or is general educational knowledge clearly presented as
such. Answers never contain live prices, predictions, or advice.

To maintain: add an entry with `id`, user-question `keywords`, and an
answer per supported language (`en`, `ta` Tamil script, `tg` Tanglish).
Missing languages fall back to English.
"""
import re

# --------------------------------------------------------------------------
# Knowledge entries: id -> {category, keywords, en, ta, tg}
# --------------------------------------------------------------------------

ENTRIES = {
    "project_overview": {
        "category": "project",
        "keywords": ["market ai tracker", "this app", "this platform", "this project",
                     "about this", "what is this", "introduce"],
        "en": "Market AI Tracker is a free, public AI-powered stock analytics platform by Ragul G. It combines technical indicators (RSI, SMA, EMA, MACD, Bollinger Bands, ATR), explainable BUY/SELL/HOLD signals, ML price forecasts with validation metrics, news sentiment, multi-stock comparison and a browser-local portfolio tracker. Market data is delayed Yahoo Finance data — it is educational, not financial advice, and no account is needed to use the dashboard.",
        "ta": "Market AI Tracker என்பது Ragul G உருவாக்கிய இலவச, பொதுவான AI பங்கு பகுப்பாய்வு தளம். இதில் RSI, SMA, EMA, MACD, Bollinger Bands, ATR போன்ற indicators, விளக்கத்துடன் கூடிய BUY/SELL/HOLD signals, ML விலை கணிப்புகள், செய்தி sentiment, பல பங்கு ஒப்பீடு மற்றும் portfolio tracker உள்ளன. தரவு தாமதமான Yahoo Finance தரவு — இது கல்விக்காக மட்டுமே, நிதி ஆலோசனை அல்ல. Dashboard பயன்படுத்த account தேவையில்லை.",
        "tg": "Market AI Tracker oru free, public AI stock analytics platform. Idhula RSI, SMA, EMA, MACD, Bollinger Bands, ATR indicators, explainable BUY/SELL/HOLD signals, ML forecasts, news sentiment, multi-stock compare, portfolio tracker ellame irukku. Data delayed Yahoo Finance data — idhu educational, financial advice illa. Dashboard use panna account thevai illa.",
    },
    "tech_stack": {
        "category": "project",
        "keywords": ["tech stack", "technologies", "technology used", "built with",
                     "frameworks", "what is it built", "react and flask"],
        "en": "Frontend: React 19 (Create React App), ApexCharts for price charts, Chart.js for the forecast chart, Axios for API calls. Backend: Python Flask with flask-cors and gunicorn, yfinance for Yahoo Finance data, pandas/numpy plus the `ta` library for indicators, and scikit-learn for ML models. Deployment is Vercel (frontend) and Render (backend). There is no database — portfolio and recents live in the browser.",
        "ta": "Frontend: React 19, ApexCharts, Chart.js, Axios. Backend: Python Flask, flask-cors, gunicorn; தரவுக்கு yfinance; indicators-க்கு pandas/numpy மற்றும் `ta` library; ML-க்கு scikit-learn. Frontend Vercel-லும் backend Render-லும் deploy செய்யப்பட்டுள்ளன. Database கிடையாது — portfolio மற்றும் recents browser-ல் மட்டுமே சேமிக்கப்படும்.",
        "tg": "Frontend: React 19, ApexCharts, Chart.js, Axios. Backend: Python Flask, yfinance, pandas/numpy, `ta` library, scikit-learn. Frontend Vercel, backend Render. Database kedayadhu — portfolio browser localStorage-la mattum dhaan irukkum.",
    },
    "architecture": {
        "category": "architecture",
        "keywords": ["architecture", "data flow", "system design", "how does it work internally",
                     "frontend and backend", "how is the app built"],
        "en": "The browser runs a React single-page app with lightweight state-based routing (no router library). Pages call one Axios service layer, which talks to the Flask REST API. Flask fetches delayed OHLCV/quote data from Yahoo Finance via yfinance (with a small in-memory TTL cache), computes indicators, signals and ML forecasts server-side, and returns JSON for the charts. The optional AI provider is only used by the assistant chat and its key stays on the backend.",
        "ta": "Browser-ல் React single-page app இயங்கும்; routing state-based ஆகும். Pages Axios service layer மூலம் Flask API-யை அழைக்கும். Flask, yfinance வழியாக Yahoo Finance தரவைப் பெற்று (TTL cache உடன்), indicators, signals, ML forecasts கணக்கிட்டு JSON திருப்பும். AI provider விருப்பத்தேர்வாக assistant-க்கு மட்டும்; அதன் key backend-ல் மட்டுமே இருக்கும்.",
        "tg": "Browser-la React SPA run aagum. Pages Axios service layer vazhiya Flask API-a call pannum. Flask yfinance vazhiya Yahoo data eduthu, indicators, signals, ML forecasts compute panni JSON thiruppum. AI provider optional, assistant-kku mattum — key backend-la dhaan irukkum.",
    },
    "dashboard_howto": {
        "category": "usage",
        "keywords": ["dashboard", "how to use", "how do i use", "navigate", "get started",
                     "start using", "which page"],
        "en": "Start on Home, then Explore Dashboard. Dashboard shows one selected symbol: quote summary, signal, news, forecast and price/indicator charts. Use the search box (top) to change symbol. Markets lists curated watchlists (Popular, India, US, ETFs, Gold, Indexes); Compare puts 2–6 symbols side by side; Portfolio tracks holdings you add locally; News shows headlines and sentiment; Analytics shows model metrics and methodology for the selected symbol; Settings shows API health and lets you clear local data. The Ask AI button (bottom-right on dashboard pages) opens this assistant.",
        "ta": "Home பக்கத்திலிருந்து Explore Dashboard-ஐத் தேர்ந்தெடுக்கவும். Dashboard-ல் தேர்ந்தெடுத்த பங்கின் விலை சுருக்கம், signal, செய்திகள், forecast மற்றும் chart-கள் தெரியும். பங்கை மாற்ற மேலே உள்ள search box-ஐப் பயன்படுத்தவும். Markets-ல் curated watchlists, Compare-ல் 2–6 பங்குகள் ஒப்பீடு, Portfolio-ல் உங்கள் holdings, News, Analytics (model details), Settings ஆகியவை உள்ளன. Ask AI பொத்தான் இந்த assistant-ஐத் திறக்கும்.",
        "tg": "Home-la irundhu Explore Dashboard press pannunga. Dashboard-la selected stock oda quote, signal, news, forecast, charts theriyum. Stock change panna top search box use pannunga. Markets, Compare (2–6 stocks), Portfolio, News, Analytics, Settings pages irukku. Ask AI button indha assistant-a open pannum.",
    },
    "stock_search": {
        "category": "usage",
        "keywords": ["stock search", "search for a stock", "find a stock", "symbol search",
                     "search box", "ticker search", "look up"],
        "en": "Use the search box in the top navigation (or Settings is not needed): type a company name or ticker such as TCS, INFY, RELIANCE or AAPL and pick from debounced suggestions. Common Indian tickers are auto-suffixed (.NS for NSE, .BO for BSE — e.g. TCS becomes TCS.NS) and Yahoo search covers symbols beyond the curated lists. If a symbol is unsupported, the app shows a clear error instead of fake data.",
        "ta": "மேல் navigation-ல் உள்ள search box-ஐப் பயன்படுத்தவும்: TCS, INFY, RELIANCE, AAPL போன்ற பெயர் அல்லது ticker-ஐத் தட்டச்சு செய்து பரிந்துரைகளிலிருந்து தேர்ந்தெடுக்கவும். இந்திய ticker-களுக்கு .NS (NSE) / .BO (BSE) தானாகச் சேரும். ஆதரிக்கப்படாத symbol-க்கு போலி தரவுக்குப் பதிலாகத் தெளிவான பிழை காட்டப்படும்.",
        "tg": "Top navigation search box-la TCS, INFY, AAPL madhiri name/ticker type panni suggestions-la irundhu select pannunga. Indian tickers-ku .NS/.BO auto add aagum. Supported illadha symbol-ku fake data kaattama clear error varum.",
    },
    "market_data": {
        "category": "project",
        "keywords": ["market data", "data source", "delayed data", "real time", "real-time",
                     "live data", "yahoo finance", "how fresh"],
        "en": "Prices come from Yahoo Finance via the yfinance library on the backend, so quotes are delayed (not tick-by-tick real-time). Responses are cached briefly to limit provider calls: quotes ~60 seconds, history ~5 minutes, forecasts ~30 minutes. Chart ranges cover 1D, 5D, 1M, 3M, 6M, 1Y, 2Y and 5Y where the provider supports them. Treat every price here as delayed reference data.",
        "ta": "விலைகள் backend-ல் yfinance வழியாக Yahoo Finance-லிருந்து வரும்; எனவே quotes தாமதமானவை (real-time tick தரவு அல்ல). Cache: quote ~60 வினாடிகள், history ~5 நிமிடங்கள், forecast ~30 நிமிடங்கள். Chart ranges: 1D முதல் 5Y வரை. எல்லா விலைகளையும் தாமதமான குறிப்புத் தரவாகப் பாருங்கள்.",
        "tg": "Prices backend-la yfinance vazhiya Yahoo Finance-la irundhu varum — quotes delayed, real-time tick data illa. Cache: quote ~60 sec, history ~5 min, forecast ~30 min. Ellame delayed reference data nu dhaan eduthukkanum.",
    },
    "sma": {
        "category": "indicator",
        "keywords": ["sma", "simple moving average", "moving average", "sma20", "sma50", "sma200"],
        "en": "SMA (Simple Moving Average) is the average closing price over a period. SMA20 averages the last 20 closes; SMA50 and SMA200 look further back. Traders use them to see trend direction: price above SMA50 is often read as a medium-term uptrend, and a 50-day crossing above the 200-day (a golden cross) is treated as a long-term bullish sign. Example: closes 100, 102, 104, 106, 108 give SMA5 = 104. It smooths noise but reacts slowly.",
        "ta": "SMA (Simple Moving Average) என்பது குறிப்பிட்ட நாட்களின் சராசரி முடிவு விலை. SMA20 என்பது கடந்த 20 நாட்களின் சராசரி. விலை SMA50-க்கு மேல் இருந்தால் நடுத்தர காலப் போக்கு மேல்நோக்கி என்றும், SMA50, SMA200-ஐ மேலே கடந்தால் (golden cross) நீண்ட கால bullish அறிகுறி என்றும் பலர் பார்ப்பார்கள். உதாரணம்: 100, 102, 104, 106, 108 என்றால் SMA5 = 104.",
        "tg": "SMA na simple moving average — last 20 days closing price oda average dhaan SMA20. Price SMA50 mela irundha medium-term uptrend nu solluvanga. Example: 100, 102, 104, 106, 108 na SMA5 = 104. Noise-a smooth pannum, aana slow-va react pannum.",
    },
    "ema": {
        "category": "indicator",
        "keywords": ["ema", "exponential moving average", "ema20", "ema50", "ema200"],
        "en": "EMA (Exponential Moving Average) is like SMA but weights recent prices more, so it reacts faster to new moves. This project shows EMA20/50/200. EMA20 above EMA50 is treated as bullish momentum in the signal rules; price crossing EMA20 is often used as a short-term momentum check. Example: after a sudden jump, EMA rises faster than SMA of the same period.",
        "ta": "EMA (Exponential Moving Average) என்பது SMA போன்றதே, ஆனால் சமீபத்திய விலைகளுக்கு அதிக முக்கியத்துவம் தரும்; எனவே வேகமாக எதிர்வினையாற்றும். இந்த project-ல் EMA20/50/200 காணப்படும். EMA20, EMA50-க்கு மேல் இருந்தால் bullish momentum என signal rules காட்டும். திடீர் உயர்வுக்குப் பிறகு EMA, SMA-வை விட வேகமாக உயரும்.",
        "tg": "EMA na SMA madhiri dhaan, aana recent prices-ku adhiga weight kudukum, adhanala fast-a react pannum. Project-la EMA20/50/200 irukku. EMA20 mela EMA50 irundha bullish momentum nu signal rules sollum.",
    },
    "rsi": {
        "category": "indicator",
        "keywords": ["rsi", "relative strength index", "rsi na enna", "rsi enna",
                     "overbought", "oversold"],
        "en": "RSI (Relative Strength Index, here 14-period) measures momentum on a 0–100 scale from recent gains vs losses. Above 70 is usually called overbought (pullback risk), below 30 oversold (weak momentum); 40–70 is the healthier zone used by this project's signal. Example: RSI 78 after a steep rise suggests the move may be stretched, not that a fall is guaranteed. It is a momentum gauge, not a prediction.",
        "ta": "RSI (Relative Strength Index, இங்கு 14-period) என்பது சமீபத்திய ஏற்ற இறக்கங்களிலிருந்து momentum-ஐ 0–100 அளவில் காட்டும். 70-க்கு மேல் overbought (சரிவு ஆபத்து), 30-க்கு கீழ் oversold என்று பொதுவாகச் சொல்லப்படும்; 40–70 ஆரோக்கியமான பகுதி. உதாரணம்: RSI 78 என்றால் ஏற்றம் நீண்டிருக்கலாம், வீழ்ச்சி உறுதி என்று அர்த்தமல்ல. இது momentum அளவீடு, கணிப்பு அல்ல.",
        "tg": "RSI na momentum measure pannudhu, 0–100 scale-la. 70 mela overbought, 30 keezha oversold nu solluvanga. Example: RSI 78 na rise romba stretch aayirukkalam, fall guarantee illa. Idhu momentum gauge, prediction illa.",
    },
    "macd": {
        "category": "indicator",
        "keywords": ["macd", "moving average convergence", "macd na enna", "macd enna"],
        "en": "MACD (12, 26, 9) compares a fast 12-day EMA with a slow 26-day EMA. When the MACD line is above its 9-day signal line (positive histogram), momentum is treated as bullish by this project's signal; below it, bearish. Crossovers are used as momentum-change hints, not standalone buy/sell triggers. Example: MACD crossing above its signal line after a downtrend suggests selling momentum may be fading.",
        "ta": "MACD என்பது 12-day EMA-வையும் 26-day EMA-வையும் ஒப்பிடும் (signal line = 9-day). MACD line, signal line-க்கு மேல் இருந்தால் (positive histogram) momentum bullish என இந்த project-ன் signal கருதும்; கீழ் இருந்தால் bearish. Crossover என்பது momentum மாற்றத்தின் அறிகுறி, தனியாக வாங்க/விற்கத் தூண்டுதல் அல்ல.",
        "tg": "MACD na 12-day EMA vs 26-day EMA compare pannum. MACD line signal line mela irundha bullish momentum, keezha irundha bearish. Crossover oru hint dhaan, direct buy/sell signal illa.",
    },
    "bollinger": {
        "category": "indicator",
        "keywords": ["bollinger", "bollinger bands"],
        "en": "Bollinger Bands (20-period, 2 standard deviations) draw an upper and lower band around the SMA20. Price near the upper band after a fast rise shows stretch/volatility; bands squeezing narrow often precede bigger moves, though direction is not guaranteed. In this project they are visual context on the chart, not a standalone signal. Example: all bands pinching together after weeks of calm often come before an expansion move.",
        "ta": "Bollinger Bands (20-period, 2 standard deviations) என்பவை SMA20-ஐச் சுற்றி மேல்/கீழ் band வரையும். வேக உயர்வுக்குப் பிறகு மேல் band அருகில் விலை இருந்தால் stretch/volatility தெரியும்; bands சுருங்கினால் பெரிய அசைவு வரலாம், திசை உறுதியல்ல. இங்கு இவை chart-ல் காட்சி சூழலுக்கு மட்டுமே.",
        "tg": "Bollinger Bands SMA20-a chuthi upper/lower band varaiyum (20 period, 2 std dev). Bands squeeze aana periya move varalam, aana direction guarantee illa. Project-la idhu chart context dhaan.",
    },
    "atr": {
        "category": "indicator",
        "keywords": ["atr", "average true range"],
        "en": "ATR (Average True Range, 14-period) measures how much a stock typically moves in a day, in price units — a volatility gauge, not a direction indicator. This project also shows ATR as a percentage of price. Example: ATR of ₹15 on a ₹1,500 stock means typical daily ranges around 1% — useful for judging whether a 3% jump is normal or unusual. The ML features use ATR% as well.",
        "ta": "ATR (Average True Range, 14-period) என்பது ஒரு பங்கு ஒரு நாளில் பொதுவாக எவ்வளவு நகரும் என்பதை விலை அளவில் காட்டும் — இது volatility அளவீடு, திசை குறிகாட்டி அல்ல. இந்த project-ல் ATR, விலையின் சதவீதமாகவும் காட்டப்படும். உதாரணம்: ₹1,500 பங்கில் ATR ₹15 என்றால் தினசரி range சுமார் 1% — 3% உயர்வு இயல்பா என மதிப்பிட உதவும்.",
        "tg": "ATR na oru stock oru naal-la evlo move aagum nu kaattum — volatility gauge, direction illa. Example: ₹1,500 stock-la ATR ₹15 na daily range ~1%. Indha 3% jump normal-a illaya nu judge panna help pannum.",
    },
    "volume": {
        "category": "indicator",
        "keywords": ["volume", "trading volume", "obv", "on balance volume"],
        "en": "Volume is how many shares traded. This project compares it with its 20-day average: a price move on above-average volume is treated as confirmed, while the same move on thin volume is weak evidence. OBV (On Balance Volume) cumulates signed volume to show whether money flow supports the trend. Example: a breakout with 2x average volume carries more weight than the same breakout on half volume.",
        "ta": "Volume என்பது வர்த்தகமான பங்குகளின் எண்ணிக்கை. இந்த project இதை 20-day சராசரியுடன் ஒப்பிடும்: சராசரிக்கு மேல் volume-உடன் நகர்வு நடந்தால் confirmed என்றும், குறைந்த volume என்றால் பலவீனமான சான்று என்றும் பார்க்கப்படும். OBV என்பது trend-ஐ money flow ஆதரிக்கிறதா எனக் காட்டும்.",
        "tg": "Volume na evlo shares trade aachu nu. Project idha 20-day average-oda compare pannum — adhiga volume-oda move confirmed, kuranja volume weak. OBV money flow trend-a support pannudha nu kaattum.",
    },
    "ml_prediction": {
        "category": "prediction",
        "keywords": ["how does prediction work", "stock prediction", "ml prediction",
                     "machine learning prediction", "prediction work", "forecast work",
                     "how does forecast", "ai prediction"],
        "en": "The forecast predicts the total return over the next 14 trading days (adjustable) from 18 features built only from past data: lagged returns (1/5/10/20d), rolling mean/volatility, RSI-14 and its change, MACD histogram, distance from SMA20/SMA50/EMA20, volume z-score, 20-day range position, ATR% and day-of-week. Three models compete — Linear Regression, Random Forest and Gradient Boosting — and the one with the lowest validation MAE is chosen. It is a statistical estimate with reported error, never a guaranteed future price.",
        "ta": "இந்த forecast அடுத்த 14 வர்த்தக நாட்களின் மொத்த return-ஐக் கணிக்கும் (மாற்றலாம்). 18 features கடந்த கால தரவிலிருந்து மட்டும்: lagged returns, rolling mean/volatility, RSI-14, MACD histogram, SMA20/SMA50/EMA20 தூரம், volume z-score, 20-day range, ATR% போன்றவை. Linear Regression, Random Forest, Gradient Boosting ஆகிய மூன்றில் validation MAE குறைந்ததே தேர்ந்தெடுக்கப்படும். இது பிழையுடன் கூடிய புள்ளியியல் மதிப்பீடு, உறுதியான விலை அல்ல.",
        "tg": "Forecast adutha 14 trading days oda total return-a predict pannum. 18 features past data-la irundhu mattum — returns, RSI, MACD, SMA/EMA distance, volume, ATR% ellame. Linear Regression, Random Forest, Gradient Boosting — validation MAE kamrana model dhaan choose aagum. Idhu estimate, guaranteed price illa.",
    },
    "ml_validation": {
        "category": "prediction",
        "keywords": ["validation", "cross validation", "how accurate", "model accuracy",
                     "accuracy of the model", "mape", "mae", "directional accuracy",
                     "metrics", "out of fold", "out-of-fold"],
        "en": "Models are validated honestly with expanding-window TimeSeriesSplit (5 folds, never shuffled) plus a purged gap so overlapping future-return windows cannot leak into training. Reported metrics: MAE/RMSE in price units, MAPE (%), directional accuracy (%), and a naive no-change baseline with a skill ratio — if skill is below 1, the model did not beat simply predicting no change, and the dashboard says so. The Analytics page shows these per symbol.",
        "ta": "Models expanding-window TimeSeriesSplit (5 folds, shuffled அல்ல) மற்றும் purged gap உடன் சரிபார்க்கப்படும்; இதனால் எதிர்கால return windows training-ல் கலக்காது. Metrics: MAE/RMSE, MAPE (%), directional accuracy (%), naive baseline மற்றும் skill ratio. Skill 1-க்குக் கீழ் என்றால் model 'மாற்றமில்லை' என்பதை வெல்லவில்லை என dashboard காட்டும். Analytics பக்கத்தில் விவரங்கள் உள்ளன.",
        "tg": "Models TimeSeriesSplit (5 folds, shuffle illa) + purged gap vechi validate pannuvanga — future data leak aagama irukkum. Metrics: MAE, MAPE, directional accuracy, naive baseline compare. Skill < 1 na model no-change predict-a vida best illa nu dashboard sollum.",
    },
    "confidence": {
        "category": "prediction",
        "keywords": ["confidence", "model confidence", "uncertainty", "prediction interval",
                     "how sure", "95 interval", "95% interval"],
        "en": "Two different things: (1) the 95% prediction interval = point forecast ± 1.96 × residual σ from out-of-fold validation — the range where the true outcome fell about 95% of the time historically. (2) Model confidence (0–100) is a documented composite of directional accuracy, MAPE and interval width. Confidence is a transparent score, NOT a probability of profit, and a wide interval means the forecast itself is unreliable even if confidence looks high.",
        "ta": "இரண்டு வேறுபட்டவை: (1) 95% prediction interval = forecast ± 1.96 × residual σ — கடந்த காலத்தில் உண்மை முடிவு சுமார் 95% இந்த வரம்பில் இருந்தது. (2) Model confidence (0–100) என்பது directional accuracy, MAPE, interval அகலம் ஆகியவற்றின் கலவை மதிப்பெண். Confidence என்பது லாபத்துக்கான நிகழ்தகவு அல்ல; interval அகலமாக இருந்தால் forecast-ஏ நம்பகமற்றது.",
        "tg": "Rendu veru: 95% prediction interval = forecast ± 1.96σ — past-la true result 95% indha range-la irundhadhu. Confidence (0–100) oru composite score, profit probability illa. Interval romba widena forecast-e reliable illa nu artham.",
    },
    "signals": {
        "category": "prediction",
        "keywords": ["buy signal", "sell signal", "hold signal", "what is a signal",
                     "signal mean", "buy sell hold", "signals work"],
        "en": "The BUY/SELL/HOLD signal is rule-based and explainable, not a magic prediction. It scores factors: price vs SMA50/SMA200 trend, EMA20 vs EMA50, RSI zone, MACD histogram sign, volume vs its 20-day average, volatility level, nearby support/resistance, and the ML forecast direction. Score ≥ +2 becomes BUY, ≤ −2 SELL, otherwise HOLD, and the dashboard lists supporting vs conflicting factors so you can check the reasoning. A BUY here is a technical summary, never a recommendation.",
        "ta": "BUY/SELL/HOLD signal rule-based மற்றும் விளக்கத்துடன் கூடியது. Factors: SMA50/SMA200 போக்கு, EMA20 vs EMA50, RSI நிலை, MACD histogram, volume சராசரி, volatility, support/resistance அருகாமை, ML forecast திசை. Score ≥ +2 என்றால் BUY, ≤ −2 என்றால் SELL, இல்லையேல் HOLD. Dashboard-ல் supporting/conflicting factors பட்டியல் காணலாம். இங்கு BUY என்பது தொழில்நுட்ப சுருக்கம், பரிந்துரை அல்ல.",
        "tg": "BUY/SELL/HOLD signal rule-based, explainable. Factors: SMA trend, EMA, RSI, MACD, volume, volatility, support/resistance, ML forecast. Score ≥ +2 na BUY, ≤ −2 na SELL, illana HOLD. Dashboard-la supporting/conflicting factors theriyum. BUY recommendation illa, technical summary dhaan.",
    },
    "news_sentiment": {
        "category": "feature",
        "keywords": ["news sentiment", "sentiment", "headlines", "news work", "news"],
        "en": "News shows real Yahoo Finance headlines for a symbol (or market news), each labelled Positive/Negative/Neutral by a transparent keyword lexicon: financial words like 'surge', 'upgrade' or 'profit' count positive; 'plunge', 'lawsuit' or 'downgrade' count negative; the label is just positives minus negatives in the headline. It is deliberately simple and labelled 'not a trained ML model' in the response — treat it as a rough headline tone, not deep analysis.",
        "ta": "News பக்கம் ஒரு பங்குக்கான உண்மையான Yahoo Finance தலைப்புகளைக் காட்டும். ஒவ்வொன்றும் Positive/Negative/Neutral என keyword lexicon மூலம் பெயரிடப்படும்: 'surge', 'upgrade' போன்றவை positive; 'plunge', 'lawsuit' போன்றவை negative. இது எளிய முறை — trained NLP model அல்ல என response-ல் குறிப்பிடப்பட்டுள்ளது. தலைப்பு தொனியின் கரடுமுரடான அளவீடாகப் பாருங்கள்.",
        "tg": "News-la real Yahoo Finance headlines varum. Ovvoru headline-um keyword lexicon vechi Positive/Negative/Neutral nu label aagum — 'surge', 'upgrade' positive, 'plunge', 'lawsuit' negative. Idhu simple method, trained NLP model illa. Rough tone indicator dhaan.",
    },
    "compare": {
        "category": "feature",
        "keywords": ["compare", "comparison", "versus", "how to compare", "side by side"],
        "en": "On the Compare page you can add 2–6 symbols (e.g. TCS.NS, INFY.NS, RELIANCE.NS) and see price, indicators, ML forecast and signal side by side. Add symbols with the picker, remove any tile to drop it, and tap a tile to open that stock in the Dashboard. Comparison symbols are remembered in your browser (localStorage), not on a server.",
        "ta": "Compare பக்கத்தில் 2–6 பங்குகளைச் (உதாரணம் TCS.NS, INFY.NS) சேர்த்து விலை, indicators, ML forecast, signal ஆகியவற்றை அருகருகே காணலாம். Symbol-ஐ picker மூலம் சேர்த்து, tile-ஐ அகற்றி, tile-ஐத் தட்டி Dashboard-ல் திறக்கலாம். தேர்வு browser localStorage-ல் மட்டுமே நினைவில் இருக்கும்.",
        "tg": "Compare page-la 2–6 stocks (TCS.NS, INFY.NS madhiri) add panni price, indicators, forecast, signal side-by-side paakkalam. Tile-a tap panna Dashboard-la open aagum. Selection browser-la mattum dhaan save aagum.",
    },
    "portfolio": {
        "category": "feature",
        "keywords": ["portfolio", "my holdings", "holdings", "track my", "profit and loss", "p/l"],
        "en": "Portfolio tracking is fully local: add a symbol with quantity and buy price, and the Portfolio page computes invested amount, current value (from delayed quotes), profit/loss and allocation. Everything is stored only in your browser's localStorage — no account, no broker login, nothing is uploaded; use Settings → Clear local data to wipe it. Because quotes are delayed and cached, values are estimates, and clearing browser data removes the portfolio.",
        "ta": "Portfolio tracking முழுக்க உங்கள் browser-ல் மட்டுமே: symbol, quantity, buy price சேர்த்தால் invested amount, தற்போதைய மதிப்பு (தாமதமான quotes மூலம்), profit/loss மற்றும் allocation கணக்கிடப்படும். எல்லாம் localStorage-ல் மட்டும் — account இல்லை, broker login இல்லை, எதுவும் upload ஆவதில்லை. அழிக்க Settings → Clear local data பயன்படுத்தவும். Quotes தாமதமானவை, எனவே மதிப்புகள் மதிப்பீடுகளே.",
        "tg": "Portfolio tracking full local: symbol + quantity + buy price add panna, invested, current value, profit/loss, allocation calculate aagum. Ellame browser localStorage-la mattum — account illa, broker login illa, upload illa. Azhikka Settings → Clear local data. Quotes delayed, so values estimate dhaan.",
    },
    "watchlists": {
        "category": "feature",
        "keywords": ["watchlist", "watchlists", "markets page", "curated lists", "popular stocks"],
        "en": "The Markets page shows curated quick-pick lists maintained in the backend config: Popular, India (NSE/BSE), US Stocks, ETFs, Gold and Indexes (NIFTY 50, BANKNIFTY, SENSEX, S&P 500, NASDAQ, Dow). These are example instruments for fast access — availability always depends on the Yahoo Finance provider, and tapping one opens it in the Dashboard. There is no personal cloud watchlist; your recent searches are kept in the browser instead.",
        "ta": "Markets பக்கத்தில் backend config-ல் உள்ள curated பட்டியல்கள்: Popular, India (NSE/BSE), US Stocks, ETFs, Gold, Indexes (NIFTY 50, BANKNIFTY, SENSEX, S&P 500, NASDAQ, Dow). இவை வேக அணுகலுக்கான உதாரணங்கள் — கிடைப்பது Yahoo provider-ஐப் பொறுத்தது. தட்டினால் Dashboard-ல் திறக்கும். Personal cloud watchlist இல்லை; சமீபத்திய தேடல்கள் browser-ல் இருக்கும்.",
        "tg": "Markets page-la curated lists irukku: Popular, India, US, ETFs, Gold, Indexes. Idhu example lists dhaan — availability Yahoo provider-a poruthadhu. Tap panna Dashboard-la open aagum. Personal cloud watchlist illa, recent searches browser-la irukkum.",
    },
    "ai_assistant": {
        "category": "project",
        "keywords": ["ai assistant", "assistant work", "what can you", "who are you",
                     "your capabilities", "chatbot", "market intelligence assistant"],
        "en": "I am the Market Intelligence assistant. Offline (free, no external AI), I can explain this project's features and architecture, stock-market concepts, indicators (SMA, EMA, RSI, MACD, Bollinger, ATR), how predictions and signals work, and how to use each page — in English, Tamil or Tanglish via the language selector. For live questions about a specific stock (its price, signal or forecast), I use the app's market data through the optional AI provider when it is configured; if it is not, I will say so clearly instead of inventing an answer.",
        "ta": "நான் Market Intelligence assistant. Offline-ல் (இலவசம், வெளி AI தேவையில்லை) இந்த project-ன் அம்சங்கள், architecture, SMA/EMA/RSI/MACD/Bollinger/ATR போன்ற indicators, prediction மற்றும் signal விளக்கங்கள், ஒவ்வொரு பக்கத்தையும் எப்படிப் பயன்படுத்துவது என்பதை English, Tamil அல்லது Tanglish-ல் விளக்குவேன். குறிப்பிட்ட பங்கின் நேரடி விலை/signal/forecast கேள்விகளுக்கு, AI provider அமைக்கப்பட்டிருந்தால் app-ன் market data-வைப் பயன்படுத்துவேன்; இல்லையெனில் போலி பதில் சொல்லாமல் தெளிவாகக் கூறுவேன்.",
        "tg": "Naan Market Intelligence assistant. Offline-la (free, external AI thevai illa) project features, architecture, SMA/EMA/RSI/MACD/Bollinger/ATR, prediction/signal explanations, pages epdi use pannuradhu — English, Tamil, Tanglish-la solluven. Specific stock oda live price/signal/forecast kelvi-kku provider configured irundha market data use pannuven; illana fake answer sollama clear-a solluven.",
    },
    "settings_troubleshooting": {
        "category": "usage",
        "keywords": ["settings", "troubleshooting", "backend not working", "not loading",
                     "api url", "backend unreachable", "symbol not found", "connection issue"],
        "en": "Troubleshooting: (1) If charts stay empty, open Settings and check Backend health; the app calls the backend URL from REACT_APP_API_URL or the Settings override (stored in localStorage) — reset it there if you moved the backend. (2) 'Symbol not found' means Yahoo does not recognise that ticker here; try the .NS suffix for NSE stocks (e.g. TCS.NS) or search from Markets. (3) Prices look a few minutes old because data is delayed and briefly cached. Settings also has Clear local data for portfolio/recents.",
        "ta": "சரிசெய்தல்: (1) Chart காலியாக இருந்தால் Settings-ல் Backend health-ஐப் பாருங்கள்; backend URL REACT_APP_API_URL அல்லது Settings override (localStorage) மூலம் வரும் — backend மாற்றினால் அங்கே reset செய்யவும். (2) 'Symbol not found' என்றால் Yahoo அந்த ticker-ஐ அறியாது; NSE பங்குகளுக்கு .NS சேர்த்து (TCS.NS) அல்லது Markets-ல் தேடவும். (3) விலைகள் சில நிமிடங்கள் பழையதாகத் தெரிவது தாமதமான, cache செய்யப்பட்ட தரவால். Settings-ல் Clear local data-வும் உள்ளது.",
        "tg": "Troubleshooting: (1) Chart empty-a irundha Settings-la Backend health check pannunga. (2) 'Symbol not found' na Yahoo andha ticker-a theriyaadhu — NSE stocks-ku .NS serthu (TCS.NS) try pannunga. (3) Prices konjam pazhaya madhiri theriyum — data delayed, cached. Settings-la Clear local data-um irukku.",
    },
    "stock_basics": {
        "category": "concept",
        "keywords": ["what is a stock", "what is a share", "stock market basics", "share market",
                     "nse", "bse", "nifty", "sensex", "what is an index"],
        "en": "A stock (share) is a small ownership slice of a company; its price moves with supply/demand and expectations. In India, major exchanges are NSE (tickers here end .NS) and BSE (.BO); US stocks trade in USD without a suffix. An index bundles many stocks — NIFTY 50 tracks 50 large NSE companies, SENSEX tracks 30 BSE companies — so the index shows overall market direction. Beginners: read the delayed quote, trend (above/below SMA50) and risk/volatility before anything else, and remember forecasts are estimates.",
        "ta": "Stock (share) என்பது ஒரு நிறுவனத்தின் சிறிய உரிமைப் பங்கு; விலை supply/demand மற்றும் எதிர்பார்ப்புகளால் நகரும். இந்தியாவில் முக்கிய exchanges: NSE (.NS), BSE (.BO); அமெரிக்க பங்குகள் USD-ல் suffix இன்றி வர்த்தகமாகும். Index பல பங்குகளைத் தொகுக்கும் — NIFTY 50, SENSEX ஆகியவை சந்தை திசையைக் காட்டும். தொடங்குபவர்கள்: முதலில் விலை, SMA50 போக்கு, volatility/risk ஆகியவற்றைப் பாருங்கள்; forecast-கள் மதிப்பீடுகளே.",
        "tg": "Stock na company-la oru chinna ownership slice. India-la NSE (.NS), BSE (.BO); US stocks USD-la suffix illaama. Index neraya stocks-a serkum — NIFTY 50, SENSEX market direction kaattum. Beginners price, trend, volatility first paarunga; forecasts estimate dhaan.",
    },
    "risk": {
        "category": "concept",
        "keywords": ["risk", "risky", "safe investment", "guaranteed", "guarantee",
                     "should i invest", "financial advice"],
        "en": "All stocks carry risk: prices can fall, predictions can be wrong, and past indicator patterns do not guarantee future moves. In this app, volatility (ATR%, annualized volatility) and conflicting signal factors are your risk cues, and the ML confidence is not a probability of profit. Nothing here — signals, forecasts, sentiment or assistant answers — is financial advice or a guaranteed outcome. Never invest money you cannot afford to lose based on any app.",
        "ta": "எல்லா பங்குகளிலும் risk உண்டு: விலைகள் வீழலாம், கணிப்புகள் தவறலாம், கடந்த patterns எதிர்காலத்தை உறுதி செய்யாது. இந்த app-ல் volatility (ATR%, annualized volatility) மற்றும் signal-ன் conflicting factors-ஏ உங்கள் risk குறிகாட்டிகள்; ML confidence லாப நிகழ்தகவு அல்ல. இங்குள்ள signals, forecasts, sentiment, assistant பதில்கள் எதுவும் நிதி ஆலோசனை அல்லது உறுதியான முடிவு அல்ல. இழக்க முடியாத பணத்தை எந்த app-ஐயும் நம்பி முதலீடு செய்யாதீர்கள்.",
        "tg": "Ella stocks-layum risk irukku: prices fall aagalam, predictions thappa pogalam. Volatility (ATR%) and signal conflicting factors dhaan risk cues. Confidence profit probability illa. Inga irukardhu edhuvume financial advice illa, guarantee-um illa. Lose panna mudiyadha kasu-a invest pannadhinga.",
    },
    "limitations": {
        "category": "project",
        "keywords": ["limitations", "what can you not", "cannot do", "not available",
                     "offline", "is it free", "no account"],
        "en": "Current limitations, honestly: market data is delayed Yahoo data (no real-time ticks or broker execution); forecasts are noisy short-horizon estimates and sometimes do not beat a no-change baseline; sentiment is a simple keyword lexicon, not NLP; portfolio/recents stay in this browser only (no cloud sync, alerts or accounts — the login page is a UI preview); and live conversational analysis needs the optional backend AI provider to be configured, while all project/concept help here works offline for free.",
        "ta": "தற்போதைய வரம்புகள் வெளிப்படையாக: சந்தைத் தரவு தாமதமான Yahoo தரவு (real-time ticks அல்லது broker execution இல்லை); forecast-கள் இரைச்சலான குறுகிய கால மதிப்பீடுகள், சில சமயம் no-change baseline-ஐ வெல்லாது; sentiment எளிய keyword lexicon (NLP அல்ல); portfolio/recents இந்த browser-ல் மட்டுமே (cloud sync, alerts, accounts இல்லை — login பக்கம் UI preview); நேரடி உரையாடல் பகுப்பாய்வுக்கு விருப்ப AI provider தேவை, ஆனால் project/concept உதவி offline-ல் இலவசமாகக் கிடைக்கும்.",
        "tg": "Limitations open-a: data delayed Yahoo data (real-time illa, trading-um illa); forecasts noisy estimates, sila time no-change baseline-a vida best illa; sentiment simple lexicon, NLP illa; portfolio browser-la mattum (cloud sync, alerts, account illa — login page UI preview); live analysis-ku optional AI provider venum, aana project/concept help offline free-a kedaikkum.",
    },
}

# Explicit language-switch phrases inside follow-up messages.
_TAMIL_RE = re.compile(r"\b(in|to|please)\s+(speak\s+)?tamil\b|\btamil\s+la\b|\btamil\b.*\b(sollu|explain|veyi)\b", re.I)
_TANGLISH_RE = re.compile(r"\btanglish\b", re.I)

_FOLLOWUP_CUES = (
    "explain more", "more detail", "elaborate", "in detail", "example",
    "for example", "what about", "and then", "continue", "go on",
)


def _fallback_reply(language, live=False):
    if language == "ta":
        if live:
            return ("நேரடி பங்கு பகுப்பாய்வுக்கு backend AI provider அமைக்கப்படவில்லை, எனவே நேரடி தரவைக் கொண்டு இங்கே பதில் சொல்ல முடியாது. "
                    "Dashboard, Markets, Compare மற்றும் Analytics பக்கங்களில் நேரடித் தரவைப் பார்க்கலாம். Offline-ல் நான் SMA, RSI, MACD, prediction, signals மற்றும் இந்த project-ன் அம்சங்களை விளக்குவேன்.")
        return ("மன்னிக்கவும், அந்தக் கேள்விக்கு நம்பகமான offline பதில் என்னிடம் இல்லை — நான் project மற்றும் கல்வி கேள்விகளுக்கு மட்டுமே பயிற்சி பெற்றுள்ளேன். "
                "இவற்றைக் கேட்டுப் பாருங்கள்: 'What is SMA?', 'Explain RSI in Tamil', 'How does prediction work?', 'What is a BUY signal?', 'How does portfolio tracking work?'")
    if language == "tanglish":
        if live:
            return ("Live stock analysis-ku backend AI provider configure aagala, adhanala live data vechi inga answer panna mudiyadhu. "
                    "Dashboard, Markets, Compare, Analytics pages-la live data paakkalam. Offline, SMA, RSI, MACD, prediction, signals, project features explain pannuven.")
        return ("Sorry, andha kelvi-ku reliable offline answer enkitta illa — naan project and concept kelvi-galukku mattum help panna mudiyum. "
                "Try: 'What is SMA?', 'Explain RSI in Tamil', 'How does prediction work?', 'What is a BUY signal?', 'How does portfolio tracking work?'")
    if live:
        return ("Live stock analysis needs the optional AI provider, which is not configured on the backend right now, so I can't answer from live data here. "
                "You can view the data directly in the Dashboard, Markets, Compare and Analytics pages. Offline, I can explain SMA, RSI, MACD, predictions, signals and this project's features.")
    return ("I don't have a reliable offline answer for that yet — I'm built for project and educational questions, and I won't guess. "
             "Try asking: 'What is SMA?', 'Explain RSI in Tamil', 'How does prediction work?', 'What is a BUY signal?', or 'How does portfolio tracking work?'")


def _normalize(text):
    return " " + re.sub(r"[^a-z0-9 ]+", " ", text.lower()) + " "


def _topic_of(text):
    """Best-matching entry id for a text, or None. Deterministic scoring."""
    if not text:
        return None
    normalized = _normalize(text)
    tokens = set(normalized.split())
    best_id, best_score = None, 0
    for entry_id, entry in ENTRIES.items():
        score = 0
        for kw in entry["keywords"]:
            kw = kw.lower()
            if " " in kw:
                if " " + kw + " " in normalized or kw in normalized:
                    score += 4
            elif kw in tokens:
                score += 2
            elif kw in normalized and len(kw) >= 4:
                score += 1
        if score > best_score:
            best_id, best_score = entry_id, score
    return best_id if best_score >= 2 else None


def answer_question(message, language="en", conversation=None):
    """Return {topic, language, reply} from the offline KB, or None.

    Follow-ups (e.g. 'explain more', 'in Tamil') inherit the topic from the
    most recent matching turn in `conversation`.
    """
    topic = _topic_of(message)
    resolved = language

    if _TANGLISH_RE.search(message or ""):
        resolved = "tanglish"
    elif _TAMIL_RE.search(message or ""):
        resolved = "ta"

    if not topic and isinstance(conversation, list):
        for item in reversed(conversation):
            if not isinstance(item, dict):
                continue
            content = item.get("content")
            if isinstance(content, str) and content.strip():
                topic = _topic_of(content)
                if topic:
                    break

    if not topic:
        return None

    entry = ENTRIES[topic]
    if resolved in ("ta", "tanglish") and resolved in entry:
        text = entry[resolved]
    else:
        text = entry["en"]
        if resolved == "hi":
            resolved = "en"  # offline KB has no Hindi answers yet; say so via en text
    return {"topic": topic, "language": resolved, "reply": text}


def fallback_reply(language="en", live=False):
    return _fallback_reply(language if language in ("ta", "tanglish") else "en", live=live)
