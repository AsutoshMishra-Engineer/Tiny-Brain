// Tiny Brains live web search routing helpers (Option A: free, keyless public sources).
//
// Pure, deterministic ES module: no npm packages, no network calls and no Cloudflare APIs, so every
// function can be unit-tested with plain Node (tests/search_routers.test.mjs). The Worker decides
// which free source to call (Open-Meteo, Frankfurter, PyPI / npm / GitHub, arXiv, Wikipedia, a user
// supplied page) from detectSearchDomains(), builds the request with the extract* helpers, guards
// user URLs with isSafePublicUrl(), and turns the responses into compact reference text with the
// format* / parse* helpers.

export const SEARCH_DOMAINS = Object.freeze([
  "weather", "currency", "releases", "research", "stats", "knowledge_graph", "url",
  "news_tech", "news_science", "news_business", "news_sports", "news_world",
]);

const str = (v) => (typeof v === "string" ? v : v == null ? "" : String(v));
const clip = (s, n) => str(s).slice(0, n);

// ---------------------------------------------------------------- weather

const WEATHER_WORD = "(?:weather|temperature|temp|forecast|rain|raining|rainfall|humidity|aqi|air\\s+quality(?:\\s+index)?|pollution\\s+level|heat\\s*wave|snow(?:fall|ing)?|wind\\s+speed)";
// "current" is not a time word here: in physics it means electric current.
const LIVE_TIME = "(?:today|tonight|tomorrow|now|right\\s+now|currently|live|at\\s+the\\s+moment|this\\s+(?:week|weekend|morning|afternoon|evening)|next\\s+(?:\\d+\\s+)?(?:days?|week))";
const WEATHER_LIVE_RES = [
  new RegExp(`\\b${WEATHER_WORD}\\b(?:\\W+\\w+){0,6}?\\W+${LIVE_TIME}\\b`, "i"),
  new RegExp(`\\b${LIVE_TIME}\\b(?:\\W+\\w+){0,4}?\\W+${WEATHER_WORD}\\b`, "i"),
  /\b(?:current|latest|live)\s+(?:weather|temperature|aqi|air\s+quality|rainfall|forecast|humidity)\b/i,
  /\b(?:weather(?:\s+forecast|\s+report)?|aqi|air\s+quality(?:\s+index)?)\s+(?:in|at|of|for|near)\s+[a-z]/i,
  /\b(?:will|is|does)\s+it\s+(?:rain|raining|snow|snowing)\b/i,
  /\bhow\s+(?:hot|cold|humid)\s+is\s+it\b/i,
  // "delhi weather", "mumbai aqi today": the whole prompt is a place followed by a weather word.
  /^(?!\s*(?:what|why|how|when|explain|define|describe|difference|types?|meaning|space|define)\b)\s*[a-z][a-z .'-]{1,40}?\s+(?:weather|aqi)(?:\s+(?:today|tomorrow|now|report|update))?\s*[?.!]*\s*$/i,
];

const PLACE_STOP_RE = /\s+(?:today|tonight|tomorrow|now|right\s+now|currently|this\s+\w+|next\s+\w+(?:\s+\w+)?|at\s+the\s+moment|in\s+(?:celsius|fahrenheit)|please|like|forecast|report|update|weather|temperature|aqi|and\s+.*|with\s+.*)\b.*$/i;
const NOT_A_PLACE = new Set(["the", "a", "an", "my", "our", "your", "this", "that", "here", "there", "it", "india's",
  "celsius", "fahrenheit", "summer", "winter", "monsoon", "general", "physics", "chemistry", "space", "the morning"]);

function tidyPlace(raw) {
  let p = str(raw).replace(PLACE_STOP_RE, "").replace(/[?.!,;:]+$/g, "")
    .replace(/^(?:the\s+)?(?:city|town|village|state)\s+of\s+/i, "")
    .replace(/\s+(?:city|district)$/i, "").trim();
  if (!p || p.length > 40 || NOT_A_PLACE.has(p.toLowerCase()) || /\d/.test(p)) return null;
  if (/^(?:what|how|why|when|is|are|explain|define|describe|difference|the|current|latest|live|today)\b/i.test(p)) return null;
  if (p.split(/\s+/).length > 4) return null;
  // Keep the user's capitals ("New York"); title-case an all-lowercase place ("cuttack" -> "Cuttack").
  if (p === p.toLowerCase()) p = p.replace(/\b([a-z])/g, (m) => m.toUpperCase());
  return p;
}

/** "weather in Cuttack tomorrow" -> "Cuttack"; "temperature in New York right now" -> "New York"; else null. */
export function extractWeatherLocation(prompt) {
  const t = str(prompt).trim();
  if (!t) return null;
  let m = t.match(new RegExp(`\\b${WEATHER_WORD}\\b(?:\\s+(?:like|today|tomorrow|now|currently|forecast|report|update))?\\s+(?:in|at|of|for|near|around)\\s+([A-Za-z][A-Za-z .'-]{0,60})`, "i"));
  if (m) { const p = tidyPlace(m[1]); if (p) return p; }
  m = t.match(/\b(?:will|is|does)\s+it\s+(?:rain|raining|snow|snowing)\b(?:\s+\w+)?\s+(?:in|at)\s+([A-Za-z][A-Za-z .'-]{0,60})/i);
  if (m) { const p = tidyPlace(m[1]); if (p) return p; }
  m = t.match(/\bhow\s+(?:hot|cold|humid)\s+is\s+it\s+(?:in|at)\s+([A-Za-z][A-Za-z .'-]{0,60})/i);
  if (m) { const p = tidyPlace(m[1]); if (p) return p; }
  // Whole prompt "<place> weather [today]": "delhi weather today", "what is the mumbai aqi now".
  m = t.match(/^\s*(?:what(?:'s|\s+is)\s+(?:the\s+)?|how\s+is\s+(?:the\s+)?|show\s+(?:me\s+)?(?:the\s+)?)?([A-Za-z][A-Za-z .'-]{1,40}?)(?:'s)?\s+(?:weather|temperature|aqi|air\s+quality)(?:\s+(?:today|tomorrow|tonight|now|right\s+now|report|forecast|update))?\s*[?.!]*\s*$/i);
  if (m && !/^(?:current|latest|live|today'?s?|the|what|how)$/i.test(m[1].trim())) {
    const p = tidyPlace(m[1].replace(/^(?:current|latest|live|today'?s?)\s+/i, ""));
    if (p) return p;
  }
  return null;
}

// WMO weather interpretation codes used by Open-Meteo.
const WMO = {
  0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast", 45: "fog", 48: "depositing rime fog",
  51: "light drizzle", 53: "moderate drizzle", 55: "dense drizzle", 56: "light freezing drizzle", 57: "dense freezing drizzle",
  61: "slight rain", 63: "moderate rain", 65: "heavy rain", 66: "light freezing rain", 67: "heavy freezing rain",
  71: "slight snowfall", 73: "moderate snowfall", 75: "heavy snowfall", 77: "snow grains",
  80: "slight rain showers", 81: "moderate rain showers", 82: "violent rain showers", 85: "slight snow showers",
  86: "heavy snow showers", 95: "thunderstorm", 96: "thunderstorm with slight hail", 99: "thunderstorm with heavy hail",
};

const num = (v) => (typeof v === "number" && Number.isFinite(v) ? v : typeof v === "string" && v.trim() !== "" && Number.isFinite(+v) ? +v : null);
const round1 = (v) => Math.round(v * 10) / 10;
const first = (arr) => (Array.isArray(arr) && arr.length ? num(arr[0]) : null);

function usAqiLabel(v) {
  if (v <= 50) return "good";
  if (v <= 100) return "moderate";
  if (v <= 150) return "unhealthy for sensitive groups";
  if (v <= 200) return "unhealthy";
  if (v <= 300) return "very unhealthy";
  return "hazardous";
}

function euAqiLabel(v) {
  if (v <= 20) return "good";
  if (v <= 40) return "fair";
  if (v <= 60) return "moderate";
  if (v <= 80) return "poor";
  if (v <= 100) return "very poor";
  return "extremely poor";
}

/** One compact line from an Open-Meteo geocoding result, forecast and (optional) air-quality response. */
export function formatWeatherContext(geoResult, forecastJson, aqiJson) {
  const geo = geoResult && typeof geoResult === "object" ? geoResult : {};
  const fc = forecastJson && typeof forecastJson === "object" ? forecastJson : {};
  const cur = fc.current && typeof fc.current === "object" ? fc.current : {};
  const legacy = fc.current_weather && typeof fc.current_weather === "object" ? fc.current_weather : {};
  const daily = fc.daily && typeof fc.daily === "object" ? fc.daily : {};

  const temp = num(cur.temperature_2m) ?? num(legacy.temperature);
  const feels = num(cur.apparent_temperature);
  const wind = num(cur.wind_speed_10m) ?? num(legacy.windspeed);
  const humidity = num(cur.relative_humidity_2m);
  const code = num(cur.weather_code) ?? num(legacy.weathercode);
  const tMin = first(daily.temperature_2m_min);
  const tMax = first(daily.temperature_2m_max);
  const rain = first(daily.precipitation_probability_max);
  if (temp === null && tMin === null && tMax === null) return null;

  const place = [geo.name, geo.admin1 && geo.admin1 !== geo.name ? geo.admin1 : "", geo.country]
    .map((x) => clip(x, 60).replace(/[\r\n<>]/g, " ").trim()).filter(Boolean).join(", ") || "the requested place";
  const parts = [];
  const now = [];
  if (temp !== null) now.push(`${round1(temp)} C`);
  if (feels !== null) now.push(`feels like ${round1(feels)} C`);
  if (code !== null && WMO[code]) now.push(WMO[code]);
  if (wind !== null) now.push(`wind ${round1(wind)} km/h`);
  if (humidity !== null) now.push(`humidity ${Math.round(humidity)}%`);
  if (now.length) parts.push(`now ${now.join(", ")}`);
  const today = [];
  if (tMin !== null) today.push(`min ${round1(tMin)} C`);
  if (tMax !== null) today.push(`max ${round1(tMax)} C`);
  if (rain !== null) today.push(`rain chance ${Math.round(rain)}%`);
  if (today.length) parts.push(`today ${today.join(", ")}`);
  const aq = aqiJson && typeof aqiJson === "object" && aqiJson.current && typeof aqiJson.current === "object" ? aqiJson.current : {};
  const us = num(aq.us_aqi);
  const eu = num(aq.european_aqi);
  const aqParts = [];
  if (us !== null) aqParts.push(`US AQI ${Math.round(us)} (${usAqiLabel(us)})`);
  if (eu !== null) aqParts.push(`European AQI ${Math.round(eu)} (${euAqiLabel(eu)})`);
  if (aqParts.length) parts.push(`air quality ${aqParts.join(", ")}`);
  const when = clip(cur.time || legacy.time || "", 20).replace(/[^\dT:-]/g, "");
  return `Live weather for ${place}${when ? ` (as of ${when.replace("T", " ")} local time)` : ""}: ${parts.join("; ")}. Source: Open-Meteo.`;
}

// ---------------------------------------------------------------- currency

// Alias -> ISO 4217 code. Multi-word aliases are matched first.
const CURRENCY_ALIASES = {
  "us dollars": "USD", "us dollar": "USD", "american dollars": "USD", "american dollar": "USD", "dollars": "USD", "dollar": "USD",
  usd: "USD", "$": "USD", "indian rupees": "INR", "indian rupee": "INR", rupees: "INR", rupee: "INR", inr: "INR", rs: "INR",
  "\u20b9": "INR", euros: "EUR", euro: "EUR", eur: "EUR", "\u20ac": "EUR", "british pounds": "GBP", "british pound": "GBP",
  "pounds sterling": "GBP", "pound sterling": "GBP", pounds: "GBP", pound: "GBP", sterling: "GBP", gbp: "GBP", "\u00a3": "GBP",
  "japanese yen": "JPY", yen: "JPY", jpy: "JPY", "uae dirhams": "AED", "uae dirham": "AED", dirhams: "AED", dirham: "AED",
  aed: "AED", "singapore dollars": "SGD", "singapore dollar": "SGD", sgd: "SGD", "australian dollars": "AUD",
  "australian dollar": "AUD", aud: "AUD", "canadian dollars": "CAD", "canadian dollar": "CAD", cad: "CAD",
  "chinese yuan": "CNY", yuan: "CNY", renminbi: "CNY", rmb: "CNY", cny: "CNY", "swiss francs": "CHF", "swiss franc": "CHF",
  chf: "CHF", "new zealand dollars": "NZD", "new zealand dollar": "NZD", nzd: "NZD", "hong kong dollars": "HKD",
  "hong kong dollar": "HKD", hkd: "HKD", "south korean won": "KRW", "korean won": "KRW", krw: "KRW", "thai baht": "THB",
  baht: "THB", thb: "THB", ringgit: "MYR", myr: "MYR", "south african rand": "ZAR", zar: "ZAR", "turkish lira": "TRY",
  "mexican pesos": "MXN", "mexican peso": "MXN", mxn: "MXN", "brazilian real": "BRL", brl: "BRL",
  "swedish krona": "SEK", sek: "SEK", "norwegian krone": "NOK", nok: "NOK", "danish krone": "DKK", dkk: "DKK",
  "polish zloty": "PLN", pln: "PLN", "indonesian rupiah": "IDR", rupiah: "IDR", idr: "IDR", "philippine peso": "PHP",
  "israeli shekel": "ILS", shekel: "ILS", ils: "ILS", "czech koruna": "CZK", czk: "CZK", "hungarian forint": "HUF",
  forint: "HUF", huf: "HUF", "icelandic krona": "ISK", isk: "ISK", "romanian leu": "RON", ron: "RON",
  "bulgarian lev": "BGN", bgn: "BGN",
};
const ISO_CODES = new Set(Object.values(CURRENCY_ALIASES));
const ALIAS_PATTERN = Object.keys(CURRENCY_ALIASES).sort((a, b) => b.length - a.length)
  .map((a) => a.replace(/[$\u20b9\u20ac\u00a3]/g, (c) => "\\" + c).replace(/ /g, "\\s+")).join("|");
// A currency token: an alias, or any 3-letter ISO code that this module knows.
const CUR_TOKEN = `(?:${ALIAS_PATTERN})`;
const SCALE = { k: 1e3, thousand: 1e3, lakh: 1e5, lakhs: 1e5, lac: 1e5, crore: 1e7, crores: 1e7, cr: 1e7, million: 1e6, mn: 1e6, billion: 1e9, bn: 1e9 };
const AMOUNT = "(\\d[\\d,]*(?:\\.\\d+)?)\\s*(k|thousand|lakhs?|lac|crores?|cr|million|mn|billion|bn)?";

const PAIR_RE = new RegExp(
  `(?:^|[^\\w$\\u20b9\\u20ac\\u00a3])(?:${AMOUNT}\\s*)?(${CUR_TOKEN})\\s*(?:${AMOUNT}\\s*)?` +
  `(?:to|in|into|=|vs\\.?|versus|against|->|/)\\s*(${CUR_TOKEN})(?![a-z])`, "i");
// "usd inr rate", "eur usd exchange rate"
const BARE_PAIR_RE = new RegExp(`(?:^|[^\\w])(${CUR_TOKEN})\\s+(${CUR_TOKEN})\\s+(?:exchange\\s+)?(?:rate|price|conversion|value)\\b`, "i");
const RATE_ONLY_RE = new RegExp(`(?:^|[^\\w])(${CUR_TOKEN})\\s+(?:exchange\\s+)?(?:rate|price|value)\\b`, "i");

function codeOf(token) {
  const key = str(token).toLowerCase().replace(/\s+/g, " ").trim();
  const code = CURRENCY_ALIASES[key] || (ISO_CODES.has(key.toUpperCase()) ? key.toUpperCase() : null);
  return code;
}

function amountOf(digits, scale) {
  if (!digits) return null;
  const n = Number(str(digits).replace(/,/g, ""));
  if (!Number.isFinite(n) || n <= 0) return null;
  const v = n * (scale ? SCALE[scale.toLowerCase()] || 1 : 1);
  return v > 0 && v < 1e15 ? v : null;
}

/** "100 usd to inr" -> { amount: 100, from: "USD", to: "INR" }; "dollar rate today" -> 1 USD to INR; else null. */
export function extractCurrencyPair(prompt) {
  const t = str(prompt).slice(0, 300);
  if (!t.trim()) return null;
  let m = t.match(PAIR_RE);
  if (m) {
    const from = codeOf(m[3]);
    const to = codeOf(m[6]);
    if (from && to && from !== to) {
      const amount = amountOf(m[1], m[2]) ?? amountOf(m[4], m[5]) ?? 1;
      return { amount, from, to };
    }
  }
  m = t.match(BARE_PAIR_RE);
  if (m) {
    const from = codeOf(m[1]);
    const to = codeOf(m[2]);
    if (from && to && from !== to) return { amount: 1, from, to };
  }
  // "dollar rate today", "euro price now": India-first, so the target is INR.
  m = t.match(RATE_ONLY_RE);
  if (m && /\b(?:today|now|current|currently|live|latest)\b/i.test(t)) {
    const from = codeOf(m[1]);
    if (from) {
      const amount = amountOf(...(t.match(new RegExp(AMOUNT, "i")) || []).slice(1, 3)) ?? 1;
      return from === "INR" ? { amount, from: "INR", to: "USD" } : { amount, from, to: "INR" };
    }
  }
  return null;
}

const fmtNumber = (v, maxFraction) => Number(v).toLocaleString("en-US", { maximumFractionDigits: maxFraction, minimumFractionDigits: 0 });

/** One line from a Frankfurter response ({amount, base, date, rates}) for `amount` units of the base. */
export function formatCurrencyContext(frankfurterJson, amount) {
  const j = frankfurterJson && typeof frankfurterJson === "object" ? frankfurterJson : null;
  if (!j || !j.rates || typeof j.rates !== "object") return null;
  const base = str(j.base).toUpperCase();
  if (!/^[A-Z]{3}$/.test(base)) return null;
  const quoted = num(j.amount) && num(j.amount) > 0 ? num(j.amount) : 1;
  const want = num(amount) && num(amount) > 0 ? num(amount) : quoted;
  const lines = [];
  for (const [code, value] of Object.entries(j.rates)) {
    const v = num(value);
    if (!/^[A-Z]{3}$/.test(code) || v === null || v <= 0) continue;
    const perUnit = v / quoted;
    lines.push(`1 ${base} = ${fmtNumber(perUnit, 4)} ${code}` +
      (want !== 1 ? `, so ${fmtNumber(want, 2)} ${base} = ${fmtNumber(perUnit * want, 2)} ${code}` : ""));
  }
  if (!lines.length) return null;
  const date = /^\d{4}-\d{2}-\d{2}$/.test(str(j.date)) ? str(j.date) : "";
  return `Exchange rate${date ? ` on ${date}` : ""} (European Central Bank reference rate via Frankfurter): ${lines.join("; ")}.`;
}

// ---------------------------------------------------------------- software releases

const PYPI = new Set(["numpy", "pandas", "scipy", "django", "flask", "fastapi", "requests", "torch", "pytorch", "tensorflow",
  "scikit-learn", "sklearn", "matplotlib", "seaborn", "pydantic", "transformers", "keras", "pip", "pytest", "sqlalchemy",
  "celery", "uvicorn", "streamlit", "langchain", "openpyxl", "pillow", "opencv-python", "jupyter", "polars", "xgboost",
  "lightgbm", "catboost", "sympy", "nltk", "spacy", "boto3", "selenium", "beautifulsoup4", "bs4", "httpx", "rapidfuzz"]);
const PYPI_ALIAS = { pytorch: "torch", sklearn: "scikit-learn", "scikit learn": "scikit-learn", bs4: "beautifulsoup4",
  beautifulsoup: "beautifulsoup4", opencv: "opencv-python", pil: "pillow" };
const NPM = new Set(["react", "react-dom", "vue", "angular", "@angular/core", "next", "nextjs", "svelte", "express", "typescript",
  "webpack", "vite", "tailwindcss", "tailwind", "jquery", "lodash", "axios", "redux", "eslint", "prettier", "nuxt", "astro",
  "jest", "vitest", "mongoose", "prisma", "electron", "three", "socket.io", "wrangler", "npm", "yarn", "pnpm"]);
const NPM_ALIAS = { nextjs: "next", "next.js": "next", tailwind: "tailwindcss", angular: "@angular/core", "vue.js": "vue",
  vuejs: "vue", "react.js": "react", reactjs: "react", "express.js": "express", expressjs: "express", "three.js": "three" };
const GITHUB = { node: "nodejs/node", nodejs: "nodejs/node", "node.js": "nodejs/node", deno: "denoland/deno", bun: "oven-sh/bun",
  rust: "rust-lang/rust", go: "golang/go", golang: "golang/go", kubernetes: "kubernetes/kubernetes", k8s: "kubernetes/kubernetes",
  vscode: "microsoft/vscode", "vs code": "microsoft/vscode", terraform: "hashicorp/terraform", docker: "moby/moby",
  ollama: "ollama/ollama", "llama.cpp": "ggml-org/llama.cpp", flutter: "flutter/flutter" };
const WIKI = { python: "Python (programming language)", java: "Java (programming language)", php: "PHP", ruby: "Ruby (programming language)",
  kotlin: "Kotlin (programming language)", swift: "Swift (programming language)", ubuntu: "Ubuntu", android: "Android (operating system)",
  ios: "iOS", windows: "Microsoft Windows", macos: "macOS", linux: "Linux kernel", "linux kernel": "Linux kernel", chrome: "Google Chrome",
  firefox: "Firefox", postgresql: "PostgreSQL", postgres: "PostgreSQL", mysql: "MySQL", "c++": "C++", csharp: "C Sharp (programming language)",
  "c#": "C Sharp (programming language)", dart: "Dart (programming language)", perl: "Perl", scala: "Scala (programming language)" };
const NOT_A_NAME = new Set(["the", "a", "an", "this", "that", "it", "its", "my", "news", "research", "update", "updates", "stable",
  "version", "versions", "release", "releases", "build", "lts", "software", "app", "model", "phone", "iphone", "android phone",
  "of", "for", "and", "what", "which", "current", "latest", "new", "newest", "recent", "is", "are"]);

function releaseTarget(rawName, explicit) {
  const name = str(rawName).toLowerCase().replace(/\s+/g, " ").replace(/[?.!,;:]+$/g, "").trim();
  if (!name || name.length > 40 || NOT_A_NAME.has(name) || /^\d+$/.test(name)) return null;
  if (explicit === "pypi") return { ecosystem: "pypi", name: PYPI_ALIAS[name] || name.replace(/\s+/g, "-") };
  if (explicit === "npm") return { ecosystem: "npm", name: NPM_ALIAS[name] || name.replace(/\s+/g, "-") };
  if (GITHUB[name]) return { ecosystem: "github", name: GITHUB[name] };
  if (WIKI[name]) return { ecosystem: "wiki", name: WIKI[name] };
  if (PYPI.has(name) || PYPI_ALIAS[name]) return { ecosystem: "pypi", name: PYPI_ALIAS[name] || name };
  if (NPM.has(name) || NPM_ALIAS[name]) return { ecosystem: "npm", name: NPM_ALIAS[name] || name };
  if (/^[\w.-]+\/[\w.-]+$/.test(name)) return { ecosystem: "github", name };
  if (name.split(" ").length > 3) return null;
  return { ecosystem: "wiki", name: str(rawName).trim().replace(/[?.!,;:]+$/g, "") };
}

const NAME = "([@\\w][\\w.+#/-]*(?:\\s+[\\w.+#-]+)?)";
const RELEASE_NOUN = "(?:stable\\s+)?(?:version|versions|release|releases|lts|update|build)";
const LATEST = "(?:latest|newest|current|most\\s+recent|recent)";

/** "latest version of numpy" -> {ecosystem: "pypi", name: "numpy"}; "latest react version" -> npm react;
 *  "latest python release" -> wiki "Python (programming language)"; "node lts version" -> github nodejs/node. */
export function extractReleaseTarget(prompt) {
  const t = str(prompt).trim().slice(0, 200);
  if (!t) return null;
  const explicit = /\b(?:pip|pypi)\b/i.test(t) ? "pypi" : /\bnpm\b(?!\s+(?:version|release))/i.test(t) ? "npm" : null;
  const tries = [
    new RegExp(`\\b${LATEST}\\s+${RELEASE_NOUN}\\s+of\\s+(?:the\\s+)?(?:(?:pip|pypi|npm)\\s+(?:package\\s+)?)?([@\\w][\\w.+#/-]*(?:\\s+(?!package\\b|library\\b|framework\\b|in\\b|for\\b|on\\b|and\\b)[\\w.+#-]+)?)`, "i"),
    new RegExp(`\\b${LATEST}\\s+(?:(?:pip|pypi|npm)\\s+(?:package\\s+)?)?${NAME}\\s+${RELEASE_NOUN}\\b`, "i"),
    new RegExp(`\\b${NAME}\\s+(?:${LATEST}\\s+)${RELEASE_NOUN}\\b`, "i"),
    new RegExp(`\\b${NAME}\\s+lts(?:\\s+version)?\\b`, "i"),
    new RegExp(`\\bwhat\\s+is\\s+the\\s+${LATEST}\\s+${NAME}\\s*[?.!]*$`, "i"),
  ];
  for (const re of tries) {
    const m = t.match(re);
    if (!m) continue;
    let name = m[1].replace(/\s+(?:package|library|framework|programming|language|js)$/i, (s) => (/js$/i.test(s) ? "js" : ""))
      .replace(/^(?:the|a)\s+/i, "").trim();
    name = name.replace(/\s+js$/i, "js").replace(/^node\s*js$/i, "node").replace(/^node\.js$/i, "node");
    const words = name.toLowerCase().split(/\s+/);
    if (words.length === 2 && NOT_A_NAME.has(words[1])) name = name.split(/\s+/)[0];
    const target = releaseTarget(name, explicit);
    if (target) return target;
  }
  return null;
}

// ---------------------------------------------------------------- domain detection

const URL_RE = /\bhttps?:\/\/[^\s<>"'`]+/i;
const NEWS_SIGNAL_RE = /\b(?:latest|recent|today'?s?|breaking|this\s+week'?s?|current|live|new)\s+(?:\w+\s+){0,3}?(?:news|headlines?|updates?|developments?|happenings|events|announcements?|launch(?:es)?)\b|\b(?:news|headlines)\s+(?:today|now|about|on|from|in)\b|\bwhat(?:'s|\s+is)\s+happening\b|\bin\s+the\s+news\b/i;
const SPORTS_RE = /\b(?:cricket|ipl|t20|odi|test\s+match|world\s+cup|football|fifa|premier\s+league|isl|hockey|kabaddi|tennis|wimbledon|badminton|chess|olympics?|asian\s+games|commonwealth\s+games|formula\s*1|f1|nba|virat|kohli|rohit|team\s+india|bcci|match|matches|tournament|league)\b/i;
const SPORTS_LIVE_RE = /\b(?:score|scores|scorecard|live|result|results|won|win|beat|today|yesterday|tonight|points\s+table|standings|schedule|fixtures?|highlights|latest|upcoming|next\s+match)\b/i;
const TECH_RE = /\b(?:ai|artificial\s+intelligence|tech|technology|software|startup|startups|smartphone|iphone|android|apple|google|microsoft|meta|amazon|nvidia|chip|chips|semiconductor|cyber\s*security|hack|data\s+breach|gadgets?|llm|robotics|5g|crypto|blockchain|app|apps|it\s+sector)\b/i;
const SCIENCE_RE = /\b(?:science|scientists?|space|isro|nasa|chandrayaan|gaganyaan|rocket|launch|mars|moon|planet|telescope|climate|physics|chemistry|biology|medicine|medical|health|vaccine|disease|virus|discovery|study|quantum|genetics|dna|fossil|earthquake)\b/i;
const BUSINESS_RE = /\b(?:business|economy|economic|market|markets|sensex|nifty|stock|stocks|shares?|ipo|rbi|repo\s+rate|budget|gdp|inflation|company|companies|earnings|profit|merger|acquisition|startup\s+funding|gold\s+price|petrol\s+price|rupee|bank|banking|trade|tariffs?)\b/i;
const PRICE_LIVE_RE = /\b(?:sensex|nifty|stock\s+market|share\s+market|stock\s+price|share\s+price|gold\s+(?:price|rate)|silver\s+(?:price|rate)|petrol\s+(?:price|rate)|diesel\s+(?:price|rate)|bitcoin\s+price)\b(?:\W+\w+){0,4}?\W+(?:today|now|live|current|latest)\b|\b(?:today'?s?|current|live|latest)\s+(?:\w+\s+){0,2}?(?:sensex|nifty|stock\s+market|share\s+market|gold\s+(?:price|rate)|petrol\s+(?:price|rate)|bitcoin\s+price)\b/i;
const RESEARCH_RE = /\barxiv\b|\b(?:latest|recent|newest|current|this\s+(?:week|month|year)'?s?)\s+(?:\w+\s+){0,4}?(?:research(?:\s+papers?)?|papers?|preprints?|publications?|breakthroughs?|discoveries|studies)\b|\bresearch\s+papers?\s+on\b/i;
const STATS_RE = /\b(?:population|gdp(?:\s+growth(?:\s+rate)?)?|inflation\s+rate|unemployment\s+rate|literacy\s+rate|per\s+capita\s+income|life\s+expectancy|fertility\s+rate|sex\s+ratio|poverty\s+rate|number\s+of\s+(?:districts|states|villages))\s+(?:of|in)\s+(?:the\s+)?[a-z]|\b(?:current|latest)\s+(?:population|gdp|inflation\s+rate|unemployment\s+rate|literacy\s+rate)\b/i;
const KG_RE = /^\s*(?:(?:please\s+)?(?:tell\s+me\s+about|who\s+(?:is|was|are|were)\s+(?:the\s+)?|biography\s+of|age\s+of|net\s+worth\s+of|founder\s+of|ceo\s+of|wife\s+of|husband\s+of|birthday\s+of|date\s+of\s+birth\s+of|(?:check\s+(?:the\s+)?)?(?:current|present)\s+(?:pm|cm|president|prime\s+minister|chief\s+minister|governor|ceo|captain)\s+of))\s*[a-z]/i;
// Prompts that are clearly code, maths or homework technique: never routed to live search
// unless they carry an explicit URL.
const CODE_OR_MATH_RE = /```|\b(?:write\s+(?:a\s+|an\s+|the\s+)?(?:code|program|function|script|query)|implement|source\s+code|function|script|debug|compile|algorithm|leetcode|regex|sql\s+query|snippet)\b|^\s*(?:calc|calculate|solve|simplify|integrate|differentiate|evaluate|prove|derive|convert\s+\d+\s*(?:km|kg|m|cm|mm|g|lb|ft|in|mi|celsius|fahrenheit|c|f)\b)|\d\s*[-+*/^=]\s*\d/i;

/** The live search domains a prompt needs, in SEARCH_DOMAINS order (an empty array for normal questions). */
export function detectSearchDomains(prompt) {
  const t = str(prompt).trim().slice(0, 800);
  const found = new Set();
  if (!t) return [];
  if (URL_RE.test(t)) found.add("url");
  const codeOrMath = CODE_OR_MATH_RE.test(t);
  if (!codeOrMath) {
    if (WEATHER_LIVE_RES.some((re) => re.test(t))) found.add("weather");
    if (extractCurrencyPair(t) || /\b(?:exchange|forex|currency)\s+rates?\b(?:\W+\w+){0,5}?\W+(?:today|now|current|live|latest)\b|\b(?:today'?s?|current|live|latest)\s+(?:\w+\s+){0,3}?(?:exchange|forex|currency)\s+rates?\b/i.test(t)) found.add("currency");
    if (extractReleaseTarget(t)) found.add("releases");
    if (RESEARCH_RE.test(t)) found.add("research");
    if (STATS_RE.test(t)) found.add("stats");
    if (KG_RE.test(t)) found.add("knowledge_graph");
    const news = NEWS_SIGNAL_RE.test(t);
    const sportsLive = SPORTS_RE.test(t) && SPORTS_LIVE_RE.test(t);
    const priceLive = PRICE_LIVE_RE.test(t);
    if (sportsLive) found.add("news_sports");
    if (priceLive || (news && BUSINESS_RE.test(t))) found.add("news_business");
    if (news && TECH_RE.test(t)) found.add("news_tech");
    if (news && SCIENCE_RE.test(t)) found.add("news_science");
    // Generic news with no more specific domain ("latest windows update" is a release, not world news).
    if (news && found.size === 0) found.add("news_world");
    if (news && /\b(?:world|global|international|election|elections|war|conflict|un|united\s+nations|summit|g20|geopolitic\w*)\b/i.test(t)) found.add("news_world");
  }
  return SEARCH_DOMAINS.filter((d) => found.has(d));
}

// ---------------------------------------------------------------- SSRF guard

const BLOCKED_HOST_SUFFIXES = [".localhost", ".local", ".internal", ".lan", ".home.arpa", ".intranet", ".corp", ".private", ".localdomain"];

function ipv4Blocked(a, b, c) {
  return a === 0 || a === 10 || a === 127 || a >= 224 ||
    (a === 100 && b >= 64 && b <= 127) ||          // CGNAT
    (a === 169 && b === 254) ||                     // link-local, cloud metadata
    (a === 172 && b >= 16 && b <= 31) ||
    (a === 192 && b === 168) ||
    (a === 192 && b === 0 && (c === 0 || c === 2)) || // IETF protocol assignments, TEST-NET-1
    (a === 198 && (b === 18 || b === 19)) ||       // benchmarking
    (a === 198 && b === 51 && c === 100) ||        // TEST-NET-2
    (a === 203 && b === 0 && c === 113);           // TEST-NET-3
}

function expandIpv6(addr) {
  let s = addr.toLowerCase();
  const v4 = s.match(/(\d+)\.(\d+)\.(\d+)\.(\d+)$/);
  if (v4) {
    const hex = (x, y) => ((+x << 8) | +y).toString(16);
    s = s.slice(0, v4.index) + hex(v4[1], v4[2]) + ":" + hex(v4[3], v4[4]);
  }
  const halves = s.split("::");
  if (halves.length > 2) return null;
  const head = halves[0] ? halves[0].split(":") : [];
  const tail = halves.length === 2 && halves[1] ? halves[1].split(":") : [];
  const missing = 8 - head.length - tail.length;
  if (halves.length === 1 ? head.length !== 8 : missing < 0) return null;
  const groups = [...head, ...Array(halves.length === 2 ? missing : 0).fill("0"), ...tail];
  if (groups.length !== 8 || groups.some((g) => !/^[0-9a-f]{1,4}$/.test(g))) return null;
  return groups.map((g) => parseInt(g, 16));
}

/** Normalised https URL for a public web page, or null for anything that could reach a private
 *  network: non-http(s) schemes, credentials, odd ports, localhost and internal names, private,
 *  loopback, link-local, CGNAT and reserved IPv4, and non-global IPv6 (only 2000::/3 is allowed). */
export function isSafePublicUrl(urlStr) {
  const raw = str(urlStr).trim();
  if (!raw || raw.length > 2048 || /[\s\u0000-\u001f\u007f\\]/.test(raw)) return null;
  if (!/^https?:\/\//i.test(raw)) return null;
  let u;
  try { u = new URL(raw); } catch (e) { return null; }
  if (u.protocol !== "http:" && u.protocol !== "https:") return null;
  if (u.username || u.password) return null;
  if (u.port && u.port !== "80" && u.port !== "443") return null;
  let host = u.hostname.toLowerCase().replace(/\.$/, "");
  if (!host) return null;
  if (host.startsWith("[")) {
    const groups = expandIpv6(host.slice(1, -1));
    if (!groups) return null;
    const firstGroup = groups[0];
    const isGlobal = (firstGroup & 0xe000) === 0x2000 && !(firstGroup === 0x2001 && groups[1] === 0x0db8);
    if (!isGlobal) return null;   // ::1, ::, ::ffff:*, fc00::/7, fe80::/10, ff00::/8 and others
  } else if (/^\d+\.\d+\.\d+\.\d+$/.test(host)) {
    const parts = host.split(".").map(Number);
    if (parts.some((p) => p > 255)) return null;
    if (ipv4Blocked(parts[0], parts[1], parts[2])) return null;
  } else {
    if (host === "localhost" || BLOCKED_HOST_SUFFIXES.some((s) => host.endsWith(s))) return null;
    if (!host.includes(".") || !/^[a-z0-9.-]+$/.test(host) || /\.\./.test(host)) return null;
    if (!/^[a-z]{2,63}$|^xn--[a-z0-9-]{1,59}$/.test(host.split(".").pop())) return null;  // real top-level domain shape
  }
  u.protocol = "https:";
  u.port = "";
  u.hostname = host;
  return u.toString();
}

// ---------------------------------------------------------------- arXiv and HTML

const NAMED_ENTITIES = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ", copy: "(c)", reg: "(R)", trade: "(TM)",
  mdash: "-", ndash: "-", hellip: "...", lsquo: "'", rsquo: "'", ldquo: '"', rdquo: '"', bull: "*", middot: "*", laquo: '"',
  raquo: '"', times: "x", divide: "/", deg: " degrees", rupee: "Rs", euro: "EUR", pound: "GBP", yen: "JPY", cent: "c" };

export function decodeEntities(text) {
  return str(text).replace(/&(#x[0-9a-f]+|#\d+|[a-z][a-z0-9]{1,10});/gi, (m, body) => {
    if (body[0] === "#") {
      const cp = body[1] === "x" || body[1] === "X" ? parseInt(body.slice(2), 16) : parseInt(body.slice(1), 10);
      if (!Number.isFinite(cp) || cp <= 0 || cp > 0x10ffff || (cp >= 0xd800 && cp <= 0xdfff)) return " ";
      if (cp < 32 && cp !== 9 && cp !== 10 && cp !== 13) return " ";
      return String.fromCodePoint(cp);
    }
    const named = NAMED_ENTITIES[body.toLowerCase()];
    return named !== undefined ? named : m;
  });
}

const squash = (s) => str(s).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, " ").replace(/\s+/g, " ").trim();
// CDATA content is literal text, so it is escaped first and survives the tag stripping ("Sparse <MoE> Routing").
const escapeCdata = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const xmlText = (s) => squash(decodeEntities(str(s).replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, (m, inner) => escapeCdata(inner)).replace(/<[^>]*>/g, " ")));

/** [{ title, published, link, authors }] from an arXiv Atom feed, at most `max` entries. */
export function parseArxivAtom(xml, max = 4) {
  const doc = str(xml).slice(0, 2000000);
  const limit = Math.max(0, Math.min(50, Math.floor(num(max) ?? 4)));
  const out = [];
  const entryRe = /<entry\b[^>]*>([\s\S]*?)<\/entry\s*>/gi;
  let m;
  while (out.length < limit && (m = entryRe.exec(doc))) {
    const e = m[1];
    const title = xmlText((e.match(/<title\b[^>]*>([\s\S]*?)<\/title\s*>/i) || [])[1]);
    if (!title) continue;
    const pubRaw = xmlText((e.match(/<published\b[^>]*>([\s\S]*?)<\/published\s*>/i) || [])[1]);
    const published = (pubRaw.match(/^\d{4}-\d{2}-\d{2}/) || [""])[0];
    let link = "";
    for (const tag of e.match(/<link\b[^>]*>/gi) || []) {
      const href = (tag.match(/\bhref\s*=\s*"([^"]*)"/i) || tag.match(/\bhref\s*=\s*'([^']*)'/i) || [])[1];
      const rel = (tag.match(/\brel\s*=\s*"([^"]*)"/i) || [])[1] || "alternate";
      const type = (tag.match(/\btype\s*=\s*"([^"]*)"/i) || [])[1] || "";
      if (href && rel === "alternate" && !/pdf/i.test(type)) { link = decodeEntities(href); break; }
    }
    if (!link) link = xmlText((e.match(/<id\b[^>]*>([\s\S]*?)<\/id\s*>/i) || [])[1]);
    link = isSafePublicUrl(link) || "";
    const authors = [];
    const authorRe = /<author\b[^>]*>[\s\S]*?<name\b[^>]*>([\s\S]*?)<\/name\s*>[\s\S]*?<\/author\s*>/gi;
    let a;
    while ((a = authorRe.exec(e)) && authors.length < 20) {
      const name = xmlText(a[1]);
      if (name) authors.push(name);
    }
    out.push({ title: clip(title, 300), published, link, authors });
  }
  return out;
}

/** { title, description, snippet } as plain text from an HTML page: scripts, styles, comments and
 *  tags removed, entities decoded, whitespace collapsed, snippet cut at a word boundary. */
export function extractReadablePageSnippet(html, maxChars = 700) {
  const limit = Math.max(50, Math.min(5000, Math.floor(num(maxChars) ?? 700)));
  let h = str(html).slice(0, 1000000);
  const title = squash(decodeEntities(((h.match(/<title\b[^>]*>([\s\S]*?)<\/title\s*>/i) || [])[1] || "").replace(/<[^>]*>/g, " "))).slice(0, 200);
  let description = "";
  for (const tag of h.match(/<meta\b[^>]*>/gi) || []) {
    if (/\b(?:name|property)\s*=\s*["'](?:description|og:description)["']/i.test(tag)) {
      const content = (tag.match(/\bcontent\s*=\s*"([^"]*)"/i) || tag.match(/\bcontent\s*=\s*'([^']*)'/i) || [])[1];
      if (content) { description = squash(decodeEntities(content)).slice(0, 300); break; }
    }
  }
  h = h
    .replace(/<!--[\s\S]*?(?:-->|$)/g, " ")
    .replace(/<(script|style|noscript|template|svg|iframe|object|canvas|head)\b[^>]*>[\s\S]*?<\/\1\s*>/gi, " ")
    .replace(/<(script|style|noscript|template|svg|iframe|object|canvas|head)\b[\s\S]*$/i, " ")  // unclosed: drop the rest
    .replace(/<(nav|footer|aside)\b[^>]*>[\s\S]*?<\/\1\s*>/gi, " ")
    .replace(/<\/?(?:p|div|br|li|h[1-6]|tr|td|th|section|article|main|blockquote|pre)\b[^>]*>/gi, " ")
    .replace(/<[^>]*>/g, " ")
    .replace(/</g, " ");
  const text = squash(decodeEntities(h));
  let snippet = text;
  if (snippet.length > limit) {
    const cut = snippet.slice(0, limit);
    const space = cut.lastIndexOf(" ");
    snippet = (space > limit * 0.6 ? cut.slice(0, space) : cut).replace(/[\s,;:.-]+$/, "") + "...";
  }
  return { title, description, snippet };
}
