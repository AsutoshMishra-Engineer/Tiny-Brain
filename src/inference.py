# Tiny Brain inference engine: one place that loads the model and answers questions.
# Used by the API (deploy/app.py), the CLI (src/generate.py), and the tests.

import ast
import math
import os
import re
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterator, List, Optional, Tuple

import torch

from src.autocorrect import autocorrect_query, build_vocab
from src.knowledge import KnowledgeBase, strip_role_prefixes
from src.synthesizer import (
    synthesize_response,
    synthesize_simplification,
    detect_coding_topic,
    synthesize_code,
    synthesize_code_for_topic,
    LANG_ALIASES,
    SOLUTIONS,
)
from src.theory import (
    detect_theory_answer,
    detect_theory_topic,
    is_simpler_request,
    synthesize_theory,
    synthesize_theory_simple,
    synthesize_theory_why,
)
from src.reasoning import CODE_WHY, is_why_request
from src.math_solver import solve_math_question
from src.conversation import (
    NO_TOPIC_ANSWER,
    RESEARCH_INTENTS,
    answer_follow_up,
    needs_topic,
    resolve_context,
    build_context,
    curated_answer_fits,
    detect_code_answer,
    is_follow_up,
    is_terminate,
    resolve,
    since_last_reset,
)
from src.formatter import format_clean_response
from src.model import TinyBrain
from src.tokenizer import Tokenizer

# A question that asks for code goes to the code paths, not the theory explainer.
CODE_REQUEST = re.compile(r"\b(?:code|coding\s+in|program|programs|script|python|javascript|java|cpp|"
                          r"implement|sketch)\b|\bc\+\+", re.I)  # "c++" ends in "+", so \b cannot follow it

_LINK_REQUEST_RE = re.compile(r"\b(?:website|web\s*site|portal|url|links?)\b", re.I)
_ANSWER_URL_RE = re.compile(
    r"https?://|\bwww\.[a-z0-9-]+|\b[a-z0-9-]{2,}\.(?:gov\.in|nic\.in|ac\.in|edu\.in|org\.in|res\.in|co\.in|com|org|edu|gov|net)\b",
    re.I,
)


def _is_link_request(query: str) -> bool:
    """True when the user is explicitly asking for a website/portal/URL link (excluding DSA linked lists)."""
    q = (query or "").strip()
    if re.search(r"\blinked[\s-]+lists?\b|\bhyperlink\b", q, re.I):
        return False
    return bool(_LINK_REQUEST_RE.search(q))


def _answer_has_web_link(answer: str) -> bool:
    """True when a curated answer contains a concrete website domain or URL."""
    return bool(_ANSWER_URL_RE.search(answer or ""))


# Questions whose answer changes over time. The static knowledge base is skipped for them, so the
# web UI hands them to the live Edge search (Wikipedia, weather, currency, releases, research, news).
# Every rule needs a clear "live" signal (a time word, a place, a currency pair, a URL ...), so
# concept questions such as "what causes rain" or "what is an exchange rate" stay with the KB.
# "current" and "latest" are not here: in physics "current" means electric current. They count only
# directly before a weather word (rule below).
_LIVE_TIME = (r"(?:today|tonight|tomorrow|now|right\s+now|currently|live|at\s+the\s+moment|"
              r"this\s+(?:week|weekend|morning|afternoon|evening|month)|next\s+(?:\d+\s+)?(?:days?|week)|"
              r"(?:this|next)\s+hour)")
_WEATHER_WORD = (r"(?:weather|temperature|temp|forecast|rain|raining|rainfall|humidity|aqi|air\s+quality(?:\s+index)?|"
                 r"pollution\s+level|heat\s*wave|snow(?:fall|ing)?|wind\s+speed)")
_CUR = (r"(?:usd|inr|eur|gbp|jpy|aed|sgd|aud|cad|cny|chf|nzd|hkd|sar|qar|kwd|bdt|npr|lkr|pkr|thb|myr|krw|rub|zar|"
        r"dollars?|rupees?|rs|euros?|pounds?(?=\s+(?:to|in|into|rate|sterling))|sterling|yen|yuan|dirhams?|"
        r"riyals?|francs?|ringgit|baht|won|taka|bitcoin|btc)")
_RELEASE_NOUN = r"(?:version|versions|release|releases|lts|update|build)"
_NEWS_NOUN = (r"(?:news|headlines?|updates?|developments?|happenings|events|scores?|results?|match(?:es)?|"
              r"standings|points\s+table|announcements?|launch(?:es)?)")
_PRICE_WORD = (r"(?:sensex|nifty|stock\s+market|share\s+market|stock\s+price|share\s+price|gold\s+(?:price|rate)|"
               r"silver\s+(?:price|rate)|petrol\s+(?:price|rate)|diesel\s+(?:price|rate)|bitcoin\s+price|crypto\s+prices?)")
_URL_VERB = (r"(?:summari[sz]e|summary|read|check|open|visit|fetch|analy[sz]e|explain|review|scrape|look\s+at|"
             r"go\s+to|browse|describe|what\s+(?:is|does)|tell\s+me\s+about|about|tl;?dr)")

_FRESHNESS_REQUEST_RE = re.compile(
    "|".join([
        # Existing rules: live news and current office holders.
        r"\b(?:latest\s+news|today'?s?\s+(?:news|headlines?)|breaking\s+news|current\s+(?:news|headlines?))\b",
        r"\b(?:current|present|incumbent)\s+(?:pm|cm|president|prime\s+minister|chief\s+minister|governor|cji|"
        r"chief\s+justice|minister)\b",
        # Weather, temperature, rain forecast and air quality, with a time word or a place.
        rf"\b{_WEATHER_WORD}\b(?:\W+\w+){{0,6}}?\W+{_LIVE_TIME}\b",
        rf"\b{_LIVE_TIME}\b(?:\W+\w+){{0,4}}?\W+{_WEATHER_WORD}\b",
        r"\b(?:weather(?:\s+forecast|\s+report)?|aqi|air\s+quality(?:\s+index)?)\s+(?:in|at|of|for|near)\s+[a-z]",
        r"\b(?:current|latest|live)\s+(?:weather|temperature|aqi|air\s+quality|rainfall|forecast|humidity)\b",
        r"\b(?:will|is|does)\s+it\s+(?:rain|raining|snow|snowing)\b",
        r"\bhow\s+(?:hot|cold|humid)\s+is\s+it\b",
        # Currency conversion and exchange rates.
        rf"\b(?:\d[\d,]*(?:\.\d+)?\s*)?{_CUR}\s+(?:to|in|into|=|vs|versus|against)\s+{_CUR}\b",
        rf"\b{_CUR}\s+(?:to\s+)?{_CUR}\s+(?:exchange\s+)?(?:rate|price|conversion|value)\b",
        rf"\b{_CUR}\s+(?:exchange\s+)?(?:rate|price|value)\s+(?:today|now|live|currently)\b",
        rf"\b(?:exchange|forex|conversion|currency)\s+rates?\b(?:\W+\w+){{0,5}}?\W+(?:today|now|current|live|latest)\b",
        r"\b(?:today'?s?|current|live|latest)\s+(?:\w+\s+){0,3}?(?:exchange|forex|currency)\s+rates?\b",
        rf"\b(?:exchange|conversion)\s+rate\s+(?:of|for|between)\s+(?:the\s+)?{_CUR}\b",
        # Latest software, package and framework releases.
        rf"\b(?:latest|newest|current|recent)\s+(?:stable\s+|lts\s+)?{_RELEASE_NOUN}\s+of\s+[a-z]",
        rf"\b(?:latest|newest|current|recent)\s+[\w.+#-]+(?:\s+[\w.+#-]+)?\s+(?:stable\s+)?{_RELEASE_NOUN}\b",
        rf"\b[\w.+#-]+\s+(?:latest|newest|current)\s+(?:stable\s+)?{_RELEASE_NOUN}\b",
        r"\b(?:node(?:\s*js)?|nodejs|ubuntu|java|python|android|ios)\s+lts\b",
        r"\b(?:released|launched)\s+(?:this|last)\s+(?:week|month|year)\b",
        # Recent research papers.
        r"\barxiv\b",
        r"\b(?:latest|recent|newest|current|this\s+(?:week|month|year)'?s?)\s+(?:\w+\s+){0,4}?"
        r"(?:research(?:\s+papers?)?|papers?|preprints?|publications?|breakthroughs?|discoveries)\b",
        # Recent news and updates in any field, and live market prices.
        rf"\b(?:latest|recent|today'?s?|current|breaking|live)\s+(?:\w+\s+){{0,3}}?{_NEWS_NOUN}\b",
        r"\b(?:news|headlines)\s+(?:today|now|this\s+week)\b",
        r"\bwho\s+won\s+(?:\w+\s+){0,4}?(?:yesterday|today|last\s+night|this\s+week)\b",
        rf"\b{_PRICE_WORD}\b(?:\W+\w+){{0,4}}?\W+(?:today|now|live|current|latest)\b",
        rf"\b(?:today'?s?|current|live|latest)\s+(?:\w+\s+){{0,2}}?{_PRICE_WORD}\b",
        # An explicit web address with a request to read, check or summarise it (or the URL alone).
        rf"\b{_URL_VERB}\b.*\bhttps?://\S+",
        rf"\bhttps?://\S+.*\b{_URL_VERB}\b",
        r"^\s*<?https?://\S+>?\s*[?.!]*\s*$",
    ]),
    re.I,
)


def _is_live_freshness_request(query: str) -> bool:
    """True when the answer depends on live data: news, current office holders, weather, exchange
    rates, latest software releases, recent research, market prices, or reading a given web page."""
    return bool(_FRESHNESS_REQUEST_RE.search(query or ""))

STATUS_ANSWER = ("Tiny Brains is online and ready. Ask any question in coding, mathematics, physics, "
                 "chemistry, or system design.")

# Copied maths and typography -> plain ASCII, so "2x − 4 = 0" or "x²" reach the solvers intact.
_UNICODE_MAP = {
    "\u00d7": "*", "\u22c5": "*", "\u00b7": "*", "\u2217": "*",          # multiplication signs
    "\u00f7": "/", "\u2215": "/", "\u2044": "/",                          # division signs
    "\u2212": "-", "\u2013": "-", "\u2014": "-", "\u2010": "-", "\u2011": "-",  # minus and dashes
    "\u03c0": "pi", "\u221e": "infinity", "\u221a": "sqrt",
    "\u2264": "<=", "\u2265": ">=", "\u2260": "!=", "\u2248": "~=", "\u2192": "->",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u2032": "'",
    "\u2026": "...", "\u00a0": " ", "\u2009": " ", "\u202f": " ", "\u3000": " ",
    "\u200b": "", "\u200c": "", "\u200d": "", "\ufeff": "",                # zero-width characters
}
_SUPERSCRIPTS = {"\u2070": "0", "\u00b9": "1", "\u00b2": "2", "\u00b3": "3", "\u2074": "4", "\u2075": "5",
                 "\u2076": "6", "\u2077": "7", "\u2078": "8", "\u2079": "9", "\u207b": "-", "\u207f": "n"}
_SUPERSCRIPT_RUN = re.compile("[" + "".join(_SUPERSCRIPTS) + "]+")
_UNICODE_RE = re.compile("|".join(re.escape(k) for k in _UNICODE_MAP))


def _normalize_user_input(text: str) -> str:
    """Clean ASCII from copied text: maths symbols, smart quotes, superscripts and odd spaces.

    Runs of spaces and tabs are collapsed outside fenced code blocks; newlines, and everything
    inside ``` fences, are kept exactly as written.
    """
    if not text:
        return text
    t = _SUPERSCRIPT_RUN.sub(lambda m: "^" + "".join(_SUPERSCRIPTS[c] for c in m.group(0)), text)
    t = _UNICODE_RE.sub(lambda m: _UNICODE_MAP[m.group(0)], t)
    t = t.replace("\r\n", "\n").replace("\r", "\n")
    out, in_code = [], False
    for line in t.split("\n"):
        fence = line.lstrip().startswith("```") and line.count("```") % 2 == 1
        if in_code:
            out.append(line)
        else:
            out.append(re.sub(r"[ \t]+", " ", line).strip())
        if fence:
            in_code = not in_code
    return "\n".join(out).strip()


TERMINATE_ANSWER = "Yes, ask me what you want! I have cleared the previous topic so we can start fresh."


def find_last_topic(history: Optional[List[dict]]) -> Tuple[Optional[str], Optional[str]]:
    """The most recent theory or coding topic in the conversation, as ("theory" | "code", key).

    Assistant answers are recognised by their headings. The search stops at the most recent user
    question that has no recognisable topic, so "why?" is never answered about an older topic.
    """
    for turn in reversed(history or []):
        content = turn.get("content", "") or ""
        role = turn.get("role")
        if role != "user":
            key = detect_theory_answer(content)
            if key:
                return "theory", key
            key = detect_code_answer(content)
            if key and key in CODE_WHY:
                return "code", key
            continue
        if is_why_request(content) or is_simpler_request(content) or is_follow_up(content):
            continue  # a follow-up of its own; the topic is further back
        key = detect_coding_topic(content)
        if key and key in CODE_WHY:
            return "code", key
        key = detect_theory_topic(content)
        if key:
            return "theory", key
        return None, None
    return None, None

ROOT = Path(__file__).resolve().parent.parent
FALLBACK_ANSWER = (
    "I am in a developing stage, so I do not have a verified answer for this specific problem yet. "
    "Later I will try to solve this correctly. Please try rephrasing your question."
)


IST_TZ = timezone(timedelta(hours=5, minutes=30), "IST")


def get_time_greeting() -> str:
    """Returns real-time greeting based on current Indian Standard Time (IST, UTC+05:30)."""
    hour = datetime.now(IST_TZ).hour
    if 5 <= hour < 12:
        return "Good morning"
    elif 12 <= hour < 17:
        return "Good afternoon"
    else:
        return "Good evening"

ALLOWED_MATH_OPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.FloorDiv: lambda a, b: a // b,
    ast.Mod: lambda a, b: a % b,
    ast.Pow: lambda a, b: a ** b,
    ast.USub: lambda a: -a,
    ast.UAdd: lambda a: a,
}

ALLOWED_MATH_FUNCS = {
    "sqrt": math.sqrt, "abs": abs, "round": round, "sin": math.sin,
    "cos": math.cos, "tan": math.tan, "log": math.log, "exp": math.exp,
    "floor": math.floor, "ceil": math.ceil, "min": min, "max": max,
}

ALLOWED_MATH_CONSTS = {"pi": math.pi, "e": math.e}
# Integer results larger than this (about 3000 decimal digits) are refused: Python cannot turn
# integers over 4300 digits into text, and such answers are not useful in a chat anyway.
MAX_RESULT_BITS = 10_000
PRONOUNS = {"it", "this", "that", "they", "them", "its"}


def _eval_ast_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp):
        op = type(node.op)
        if op in ALLOWED_MATH_OPS:
            left = _eval_ast_node(node.left)
            right = _eval_ast_node(node.right)
            if op in (ast.Div, ast.FloorDiv, ast.Mod) and right == 0:
                raise ZeroDivisionError("Division by zero")
            if op is ast.Pow:
                if abs(right) > 1000 or (abs(left) > 10 and abs(right) > 20):
                    raise ValueError("Exponent or result too large")
                # A huge base with a small exponent ("999...9 ** 9") is still a huge result.
                if isinstance(left, int) and abs(left) > 1 and abs(right) * abs(left).bit_length() > MAX_RESULT_BITS:
                    raise ValueError("Result too large")
            result = ALLOWED_MATH_OPS[op](left, right)
            # Products of long numbers can also outgrow what str() may print (4300 digits).
            if isinstance(result, int) and result.bit_length() > MAX_RESULT_BITS:
                raise ValueError("Result too large")
            return result
    if isinstance(node, ast.UnaryOp):
        op = type(node.op)
        if op in ALLOWED_MATH_OPS:
            return ALLOWED_MATH_OPS[op](_eval_ast_node(node.operand))
    if isinstance(node, ast.Name) and node.id in ALLOWED_MATH_CONSTS:
        return ALLOWED_MATH_CONSTS[node.id]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        fn_name = node.func.id
        if fn_name in ALLOWED_MATH_FUNCS:
            args = [_eval_ast_node(arg) for arg in node.args]
            return ALLOWED_MATH_FUNCS[fn_name](*args)
    raise ValueError("Unsupported or unsafe math expression")


def _expand_indian_number_words(s: str) -> str:
    """Convert inline '2.5 lakh' or '3 crore' inside arithmetic into plain numbers."""
    mults = {
        "thousand": 1_000, "thousands": 1_000,
        "lakh": 100_000, "lakhs": 100_000, "lac": 100_000, "lacs": 100_000,
        "million": 1_000_000, "millions": 1_000_000,
        "crore": 10_000_000, "crores": 10_000_000,
    }
    def _rep(m):
        val = float(m.group(1)) * mults[m.group(2).lower()]
        return str(int(val)) if val.is_integer() else str(val)
    return re.sub(
        r"\b(\d+(?:\.\d+)?)\s*(thousands?|lakhs?|lacs?|millions?|crores?)\b",
        _rep,
        s,
        flags=re.I,
    )


def safe_math_eval(expr_str: str) -> Optional[float | int]:
    """Safe pure-Python math evaluation without eval() or arbitrary code execution."""
    s = expr_str.strip().lower()
    s = re.sub(r"^(?:calc|calculate|evaluate|eval|what is|compute)\s+", "", s).strip()
    s = _expand_indian_number_words(s)
    pct = re.match(r"^(\d+(?:\.\d+)?)\s*(?:%|percent)\s+of\s+(\d+(?:\.\d+)?)$", s)
    if pct:
        v = float(pct.group(1)) * float(pct.group(2)) / 100.0
        return int(v) if v.is_integer() else round(v, 6)
    s = s.replace("^", "**")
    s = s.rstrip("=?")
    if not s or not re.search(r"\d", s):
        return None
    try:
        tree = ast.parse(s, mode="eval")
        val = _eval_ast_node(tree.body)
        if isinstance(val, float) and val.is_integer():
            return int(val)
        return round(val, 6) if isinstance(val, float) else val
    except Exception:
        return None


# Unit conversion tables
LENGTH_UNITS = {
    "m": 1.0, "meter": 1.0, "meters": 1.0, "metre": 1.0, "metres": 1.0,
    "km": 1000.0, "kilometer": 1000.0, "kilometers": 1000.0, "kilometre": 1000.0, "kilometres": 1000.0,
    "cm": 0.01, "centimeter": 0.01, "centimeters": 0.01,
    "mm": 0.001, "millimeter": 0.001, "millimeters": 0.001,
    "mi": 1609.344, "mile": 1609.344, "miles": 1609.344,
    "ft": 0.3048, "foot": 0.3048, "feet": 0.3048,
    "in": 0.0254, "inch": 0.0254, "inches": 0.0254,
    "yd": 0.9144, "yard": 0.9144, "yards": 0.9144,
}

STORAGE_UNITS = {
    "b": 1.0, "byte": 1.0, "bytes": 1.0,
    "kb": 1024.0, "kilobyte": 1024.0, "kilobytes": 1024.0,
    "mb": 1024.0 ** 2, "megabyte": 1024.0 ** 2, "megabytes": 1024.0 ** 2,
    "gb": 1024.0 ** 3, "gigabyte": 1024.0 ** 3, "gigabytes": 1024.0 ** 3,
    "tb": 1024.0 ** 4, "terabyte": 1024.0 ** 4, "terabytes": 1024.0 ** 4,
    "pb": 1024.0 ** 5, "petabyte": 1024.0 ** 5, "petabytes": 1024.0 ** 5,
}

MASS_UNITS = {
    "g": 1.0, "gram": 1.0, "grams": 1.0,
    "kg": 1000.0, "kilogram": 1000.0, "kilograms": 1000.0,
    "mg": 0.001, "milligram": 0.001, "milligrams": 0.001,
    "quintal": 100000.0, "quintals": 100000.0,
    "tonne": 1000000.0, "tonnes": 1000000.0,
    "lb": 453.59237, "lbs": 453.59237, "pound": 453.59237, "pounds": 453.59237,
    "oz": 28.349523, "ounce": 28.349523, "ounces": 28.349523,
}

AREA_UNITS = {
    "sqm": 1.0, "sqmeter": 1.0, "sqmeters": 1.0, "sqmetre": 1.0, "sqmetres": 1.0,
    "sqft": 0.09290304, "sqfoot": 0.09290304, "sqfeet": 0.09290304,
    "sqkm": 1000000.0,
    "acre": 4046.8564224, "acres": 4046.8564224,
    "hectare": 10000.0, "hectares": 10000.0, "ha": 10000.0,
}

NUMBERING_UNITS = {
    "thousand": 1000.0, "thousands": 1000.0, "k": 1000.0,
    "lakh": 100000.0, "lakhs": 100000.0, "lac": 100000.0, "lacs": 100000.0,
    "million": 1000000.0, "millions": 1000000.0,
    "crore": 10000000.0, "crores": 10000000.0, "cr": 10000000.0,
    "billion": 1000000000.0, "billions": 1000000000.0,
}

TIME_UNITS = {
    "s": 1.0, "sec": 1.0, "second": 1.0, "seconds": 1.0,
    "min": 60.0, "mins": 60.0, "minute": 60.0, "minutes": 60.0,
    "hr": 3600.0, "hrs": 3600.0, "hour": 3600.0, "hours": 3600.0,
    "day": 86400.0, "days": 86400.0, "week": 604800.0, "weeks": 604800.0,
}


def convert_units(prompt: str) -> Optional[str]:
    """Safe pure-Python unit converter across length, area, digital storage, mass, time, numbering, and temperature."""
    s = prompt.strip().lower().rstrip("?!.")
    s = re.sub(r"\bsq\.?\s+(ft|foot|feet|m|meter|meters|metre|metres|km)\b", r"sq\1", s)
    m = re.match(r"^(?:convert\s+)?(\d+(?:\.\d+)?)\s*([a-zA-Z]+)\s+(?:to|in|into)\s+([a-zA-Z]+)$", s)
    if not m:
        return None

    try:
        val = float(m.group(1))
    except ValueError:
        return None

    u1 = m.group(2).lower()
    u2 = m.group(3).lower()

    # Temperature conversions
    temp_c = {"c", "celsius", "centigrade"}
    temp_f = {"f", "fahrenheit"}
    temp_k = {"k", "kelvin"}

    if u1 in temp_c and u2 in temp_f:
        res = val * 9.0 / 5.0 + 32.0
        return f"{val:g} degrees C = {res:.2f} degrees F"
    if u1 in temp_f and u2 in temp_c:
        res = (val - 32.0) * 5.0 / 9.0
        return f"{val:g} degrees F = {res:.2f} degrees C"
    if u1 in temp_c and u2 in temp_k:
        res = val + 273.15
        return f"{val:g} degrees C = {res:.2f} K"
    if u1 in temp_k and u2 in temp_c:
        res = val - 273.15
        return f"{val:g} K = {res:.2f} degrees C"

    # Standard linear table conversions
    for table in (LENGTH_UNITS, AREA_UNITS, STORAGE_UNITS, MASS_UNITS, NUMBERING_UNITS, TIME_UNITS):
        if u1 in table and u2 in table:
            res = val * table[u1] / table[u2]
            if abs(res - round(res)) < 1e-9:
                res_str = f"{int(round(res)):,}"
            elif abs(res) >= 1000:
                res_str = f"{res:,.2f}"
            else:
                res_str = f"{res:.4g}"
            return f"{val:g} {u1} = {res_str} {u2}"

    return None


def get_datetime_answer(prompt: str) -> Optional[str]:
    """Deterministic, real-time clock, weekday, date, and timezone query resolver (defaults to IST)."""
    s = prompt.strip().lower()
    s = re.sub(r"[?!.,]+$", "", s).strip()

    # Disqualify domain conceptual questions
    if any(term in s for term in ["complexity", "sharing", "epoch", "unix time", "rtt", "latency", "lead time", "diff", "delta"]):
        return None

    now_utc = datetime.now(timezone.utc)
    now_ist = datetime.now(IST_TZ)

    # Specific: Day of week
    if re.match(r"^(?:what\s+(?:day\s+(?:is\s+it|is\s+today)|is\s+today(?:'s)?\s+day)|today(?:'s)?\s+day)$", s):
        return f"Today is {now_ist.strftime('%A')}, {now_ist.strftime('%d %B %Y')} (IST)."

    # Specific: Year
    if re.match(r"^(?:what\s+year\s+is\s+(?:it|this)|current\s+year|which\s+year\s+is\s+(?:it|this))$", s):
        return f"The current year is {now_ist.year}."

    # Specific: UTC time
    if re.search(r"\b(?:in\s+utc|utc\s+time)\b", s):
        return f"Current UTC time: {now_utc.strftime('%H:%M:%S')} on {now_utc.strftime('%A, %d %B %Y')}."

    # General or India/IST time & date
    if re.match(
        r"^(?:what(?:\s+is|\s*'s)?\s+(?:the\s+)?(?:current\s+)?(?:indian\s+|ist\s+)?(?:time|date)(?:\s+in\s+(?:india|ist))?"
        r"|what\s+time\s+is\s+it(?:\s+in\s+(?:india|ist))?|current\s+(?:indian\s+|ist\s+)?(?:time|date)(?:\s+in\s+(?:india|ist))?"
        r"|time\s+now|date\s+today|today(?:'s)?\s+date|(?:time|date)\s+in\s+(?:india|ist)|ist\s+time)$",
        s,
    ):
        time_str = now_ist.strftime("%I:%M %p").lstrip("0")
        date_str = now_ist.strftime("%A, %d %B %Y")
        return f"Current time in India is {time_str} IST ({date_str}, UTC+05:30)."

    return None


def _path_from_env(var: str, default: Path) -> Path:
    value = os.getenv(var)
    if not value:
        return default
    p = Path(value)
    return p if p.is_absolute() else ROOT / p


@dataclass
class Answer:
    completion: str
    source: str                      # "knowledge", "model", "tool", or "fallback"
    tokens_generated: int = 0
    matched_question: Optional[str] = None
    suggestions: List[str] = field(default_factory=list)
    tool_used: Optional[str] = None
    latency_ms: float = 0.0
    resolved_prompt: Optional[str] = None
    corrected_prompt: Optional[str] = None  # set only when autocorrect changed the question


class Engine:
    def __init__(self, checkpoint_path: Optional[Path] = None, vocab_path: Optional[Path] = None,
                 corpus_dir: Optional[Path] = None):
        self.checkpoint_path = Path(checkpoint_path or _path_from_env("CHECKPOINT_PATH", ROOT / "checkpoints" / "best_model.pt"))
        self.vocab_path = Path(vocab_path or _path_from_env("VOCAB_PATH", ROOT / "data" / "vocab.json"))
        self.corpus_dir = Path(corpus_dir or _path_from_env("CORPUS_DIR", ROOT / "data" / "corpus"))
        self.model: Optional[TinyBrain] = None
        self.tokenizer: Optional[Tokenizer] = None
        self.info: dict = {}
        self.load_error: Optional[str] = None
        self._lock = threading.Lock()  # one generation at a time keeps CPU threads from fighting
        self.load()

    # ---------- loading ----------
    def load(self) -> None:
        try:
            ckpt = torch.load(self.checkpoint_path, map_location="cpu")
            if "vocab" in ckpt:  # new checkpoints carry their own vocabulary
                self.tokenizer = Tokenizer.from_dict(ckpt["vocab"])
            elif self.vocab_path.exists():
                self.tokenizer = Tokenizer(str(self.vocab_path))
            else:
                raise FileNotFoundError(f"vocabulary not found: {self.vocab_path}")
            if self.tokenizer.vocab_size != ckpt["config"]["vocab_size"]:
                raise ValueError(f"vocabulary has {self.tokenizer.vocab_size} tokens but the checkpoint "
                                 f"expects {ckpt['config']['vocab_size']}; retrain with python -m src.train")
            self.model = TinyBrain.from_checkpoint(ckpt)
            cfg = ckpt["config"]
            self.info = {"parameters": self.model.get_num_params(), **cfg,
                         "trained_at": ckpt.get("trained_at"), "val_loss": ckpt.get("val_loss")}
        except Exception as e:  # keep serving knowledge-base answers even without a model
            self.model, self.tokenizer = None, None
            self.load_error = f"{type(e).__name__}: {e}"
            self.info = {}

        facts = {}
        if self.info:
            facts = {"params": f"{self.info['parameters']:,}", "layers": self.info["n_layer"],
                     "heads": self.info["n_head"], "d_model": self.info["d_model"],
                     "block_size": self.info["block_size"], "vocab_size": self.info["vocab_size"]}
        self.knowledge = KnowledgeBase.from_directory(self.corpus_dir, facts=facts) if self.corpus_dir.exists() \
            else KnowledgeBase([], facts=facts)
        # Every word of the curated questions and answers: words in it are never "corrected", and the
        # frequent ones are the targets for fixing a misspelled word.
        self.autocorrect_vocab = build_vocab([p.question for p in self.knowledge.pairs] +
                                             [p.answer for p in self.knowledge.pairs])

    @property
    def model_loaded(self) -> bool:
        return self.model is not None

    # ---------- answering ----------
    def answer(self, prompt: str, max_tokens: int = 200, temperature: float = 0.0,
               top_k: Optional[int] = None, use_knowledge: bool = True,
               allow_generated: bool = False, history: Optional[List[dict]] = None,
               user_name: Optional[str] = None, simple_mode: bool = False) -> Answer:
        """
        use_knowledge=True, allow_generated=False : curated answers only; otherwise a fallback
                                                    message with related questions (default).
        use_knowledge=True, allow_generated=True  : curated answer, else the neural model's text.
        use_knowledge=False                       : neural model only.
        """
        result = None
        for item in self._run(prompt, max_tokens, temperature, top_k, use_knowledge,
                              allow_generated, history, user_name, simple_mode):
            if isinstance(item, Answer):
                result = item
        return result

    def stream(self, prompt: str, max_tokens: int = 200, temperature: float = 0.0,
               top_k: Optional[int] = None, use_knowledge: bool = True,
               allow_generated: bool = False, history: Optional[List[dict]] = None,
               user_name: Optional[str] = None, simple_mode: bool = False) -> Iterator[object]:
        """Yields text chunks as they are generated, then a final Answer with the metadata."""
        return self._run(prompt, max_tokens, temperature, top_k, use_knowledge,
                         allow_generated, history, user_name, simple_mode)

    def _run(self, prompt, max_tokens, temperature, top_k, use_knowledge, allow_generated,
             history=None, user_name=None, simple_mode=False) -> Iterator[object]:
        """Runs the answer pipeline and passes every deterministic reply through the formatter.

        Deterministic paths yield their whole answer as one chunk followed by the Answer, so the
        chunk is held back and replaced by the formatted text. The neural model streams many
        chunks; those are passed through live and its output is not reformatted.
        """
        # Autocorrect runs first, so follow-up resolution, theory and code detection, the knowledge
        # base and resolved_prompt all see the corrected question. Maths, calculator and unit
        # questions keep their expression exactly as typed (see src/autocorrect.py).
        corrected_prompt = None
        question = _normalize_user_input(strip_role_prefixes(prompt))
        fixed, changed = autocorrect_query(question, extra_vocab=getattr(self, "autocorrect_vocab", None))
        if changed:
            prompt = corrected_prompt = fixed
        held: List[str] = []
        streaming = False
        for item in self._run_raw(prompt, max_tokens, temperature, top_k, use_knowledge,
                                  allow_generated, history, user_name, simple_mode):
            if isinstance(item, Answer):
                item.corrected_prompt = corrected_prompt
            if not isinstance(item, Answer):
                if streaming:
                    yield item
                elif held:  # a second chunk before the Answer: this is a live model stream
                    streaming = True
                    yield from held
                    held.clear()
                    yield item
                else:
                    held.append(item)
                continue
            if streaming or item.source == "model":
                yield from held
            else:
                item.completion = format_clean_response(item.completion, item.source, item.tool_used)
                yield item.completion
            yield item

    def _run_raw(self, prompt, max_tokens, temperature, top_k, use_knowledge, allow_generated,
                 history=None, user_name=None, simple_mode=False) -> Iterator[object]:
        t0 = time.perf_counter()
        raw_question = _normalize_user_input(strip_role_prefixes(prompt))
        # Conversation chain: everything since the last "end chat" is one topic. A follow-up such as
        # "advantages?" or "how is it different from UDP?" becomes a full question about that topic.
        history = since_last_reset(history)
        ctx = build_context(history) if history else None
        follow = resolve(raw_question, ctx)
        question = follow.question if follow.is_follow_up else raw_question

        # 0a. Conversational Session & Task Commands: end the chain ("end chat", "drop it", "bye", ...).
        if is_terminate(raw_question):
            ans = TERMINATE_ANSWER
            yield ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(ans, "command", 0, None, [], tool_used="command", latency_ms=lat,
                         resolved_prompt=raw_question)
            return

        # A follow-up such as "what are its advantages?" when the chat has no topic yet (for example
        # right after "end chat"): ask for the topic instead of guessing.
        if needs_topic(raw_question, ctx):
            yield NO_TOPIC_ANSWER
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(NO_TOPIC_ANSWER, "context", 0, None, [], tool_used="context", latency_ms=lat,
                         resolved_prompt=question)
            return

        # 0b. Personalized User Greeting (Formal vs Casual Adaptability & Real-Time Aware)
        q_clean = raw_question.strip().lower()
        if user_name and re.match(r"^(?:hi|hello|hey|yo|sup|what'?s\s+up|good\s+(?:morning|afternoon|evening)|greetings|who\s+am\s+i|what\s+is\s+my\s+name)\b", q_clean):
            is_casual = bool(re.search(r"\b(?:yo|sup|what'?s\s+up|hey)\b", q_clean))
            time_greet = get_time_greeting()
            if is_casual:
                ans = f"Hey {user_name}! Great to see you. What are we building or debugging today?"
            else:
                ans = f"Hello {user_name}! {time_greet}. I am Tiny Brains, your autonomous programming and engineering assistant. How can I help you today?"
            yield ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(ans, "greeting", 0, None, [], tool_used="greeting", latency_ms=lat, resolved_prompt=question)
            return

        # 0b1. "Why?" follow-up: the invariant or proof behind the previous coding or theory answer.
        if history and is_why_request(raw_question):
            kind, key = find_last_topic(history)
            if kind == "theory":
                ans = synthesize_theory_why(key)
            elif kind == "code":
                ans = f"### Why It Works: {SOLUTIONS[key]['title']}\n\n{CODE_WHY[key].strip()}\n"
            else:
                ans = ("I can explain the reasoning behind the coding and theory answers I generate, "
                       "but I do not have a worked proof for the previous answer yet.")
            yield ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(ans, "reasoning", 0, None, [], tool_used="why", latency_ms=lat, resolved_prompt=question)
            return

        # 0b2. Theory "explain simpler" follow-up: if the latest topic in the conversation is a
        # theory topic (electrical, IoT, logical reasoning), answer with its simple version.
        # A coding topic found first is left to the code simplifier below.
        if history and is_simpler_request(raw_question):
            theory_topic = None
            for turn in reversed(history):
                content = turn.get("content", "")
                theory_topic = detect_theory_answer(content) or detect_theory_topic(content)
                if theory_topic or detect_coding_topic(content):
                    break
            if theory_topic:
                ans = synthesize_theory_simple(theory_topic)
                yield ans
                lat = round((time.perf_counter() - t0) * 1000, 2)
                yield Answer(ans, "theory", 0, None, [], tool_used="theory_simple", latency_ms=lat, resolved_prompt=question)
                return

        # 0b2b. Conversation follow-up about a known theory or code topic: answer from the matching
        # section of that topic (its worked example, formula, complexity, another approach, ...).
        if follow.is_follow_up:
            ans = answer_follow_up(follow, ctx)
            if ans:
                yield ans
                lat = round((time.perf_counter() - t0) * 1000, 2)
                yield Answer(ans, "context", 0, None, [], tool_used="context", latency_ms=lat, resolved_prompt=question)
                return
        # A follow-up must not just repeat the full answer about the topic it is following up on.
        repeat_key = ctx.key if (follow.is_follow_up and ctx and follow.intent not in ("about", "language", "meta")) else None

        # 0b2c. Live data (weather, exchange rates, latest releases, recent research or news, a web page
        # to read, current office holders): no static answer here can be current, so return the
        # fallback and let the web UI pass the question to the live Edge search. Code requests that
        # merely mention such data ("python web scraper for latest news") keep their code answer.
        if (_is_live_freshness_request(raw_question) or _is_live_freshness_request(question)) \
                and not detect_coding_topic(question):
            yield FALLBACK_ANSWER
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(FALLBACK_ANSWER, "fallback", 0, None, [], None, latency_ms=lat, resolved_prompt=question)
            return

        # 0b3. Theory explainer: detailed answers for electrical, electronics, IoT and logical reasoning.
        # Requests for code ("MQTT client in Python") are left to the code paths.
        theory_q = question if follow.is_follow_up else raw_question
        theory_topic = detect_theory_topic(theory_q)
        # Research follow-ups ("summarize", "compare them", "latest developments") span the whole
        # chain, so a single topic's stock answer is not a fit for them.
        chain_wide = follow.intent in RESEARCH_INTENTS
        if theory_topic == repeat_key or chain_wide:
            theory_topic = None
        if theory_topic and not detect_coding_topic(theory_q) and not CODE_REQUEST.search(theory_q):
            ans = synthesize_theory_simple(theory_topic) if simple_mode else synthesize_theory(theory_topic)
            tool_name = "theory_simple" if simple_mode else "theory"
            yield ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(ans, "theory", 0, None, [], tool_used=tool_name, latency_ms=lat, resolved_prompt=question)
            return

        # 0c. Code Simplification Handler
        if re.match(r"^(?:simplify|make it simpler|simpler|explain simpler|easier code|simpler version|i don't understand the code|can you simplify)\b", raw_question.strip().lower()):
            last_topic = None
            if history:
                for turn in reversed(history):
                    content = turn.get("content", "")
                    detected = detect_coding_topic(content)
                    if detected:
                        last_topic = detected
                        break
            if not last_topic:
                last_topic = detect_coding_topic(raw_question)

            if last_topic:
                simp_ans = synthesize_simplification(last_topic)
                if simp_ans:
                    yield simp_ans
                    lat = round((time.perf_counter() - t0) * 1000, 2)
                    yield Answer(simp_ans, "simplifier", 0, None, [], tool_used="simplifier", latency_ms=lat, resolved_prompt=question)
                    return

        # 0c2. General "explain simpler" fallback for corpus/custom topics: resolve the active
        # chain subject into an explicit beginner-friendly question for downstream AI fallback.
        if history and ctx and ctx.subject and is_simpler_request(raw_question) and not allow_generated:
            simple_q = f"Explain {ctx.subject} in simple, everyday words for a beginner."
            yield FALLBACK_ANSWER
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(FALLBACK_ANSWER, "fallback", 0, None, [], None, latency_ms=lat, resolved_prompt=simple_q)
            return

        # 0d. Language Conversion & Transliteration Follow-Up
        m_lang = re.search(r"\b(?:convert\s+to|switch\s+to|translate\s+to|show\s+in|write\s+(?:it\s+)?in|in)\s+([a-zA-Z\+#]+)\b", raw_question.strip().lower())
        if m_lang and not detect_coding_topic(raw_question):
            target_alias = m_lang.group(1).lower()
            if target_alias in LANG_ALIASES:
                target_lang = LANG_ALIASES[target_alias]
                last_topic = None
                if history:
                    for turn in reversed(history):
                        content = turn.get("content", "")
                        detected = detect_coding_topic(content)
                        if detected:
                            last_topic = detected
                            break

                if last_topic:
                    conv_ans = synthesize_code_for_topic(last_topic, target_lang)
                    if conv_ans:
                        yield conv_ans
                        lat = round((time.perf_counter() - t0) * 1000, 2)
                        yield Answer(conv_ans, "synthesizer", 0, None, [], tool_used="converter", latency_ms=lat, resolved_prompt=question)
                        return

        # 0e. Step-by-Step Logic Walkthrough Follow-Up
        if re.search(r"\b(?:explain\s+step\s+by\s+step|step\s+by\s+step|line\s+by\s+line|walk\s+me\s+through|how\s+does\s+(?:this|the)\s+code\s+work|explain\s+the\s+logic)\b", raw_question.strip().lower()):
            last_topic = None
            if history:
                for turn in reversed(history):
                    content = turn.get("content", "")
                    detected = detect_coding_topic(content)
                    if detected:
                        last_topic = detected
                        break
            if not last_topic:
                last_topic = detect_coding_topic(raw_question)

            if last_topic and last_topic in SOLUTIONS:
                entry = SOLUTIONS[last_topic]
                title = entry.get("title", last_topic)
                approach = entry.get("approach", "")
                ex_in = entry.get("in", "")
                ex_out = entry.get("out", "")
                time_c = entry.get("time", "")
                space_c = entry.get("space", "")
                code_snippet = entry.get("code", {}).get("python", "")

                step_ans = (
                    f"### Step-by-Step Logic Walkthrough: {title}\n\n"
                    f"Here is how **{title}** executes line by line:\n\n"
                    f"#### 1. Core Intuition\n"
                    f"{approach}\n\n"
                    f"#### 2. Execution Trace with Example\n"
                    f"- **Initial Input State**: `{ex_in}`\n"
                    f"- **Processing Step**: The algorithm processes the input state step by step, maintaining state invariants.\n"
                    f"- **Final Computed Output**: `{ex_out}`\n\n"
                    f"#### 3. Complexity Guarantee\n"
                    f"- **Time Complexity**: `{time_c}` (optimal bound)\n"
                    f"- **Space Complexity**: `{space_c}` (memory footprint)\n\n"
                    f"```python\n{code_snippet.strip()}\n```\n"
                )
                yield step_ans
                lat = round((time.perf_counter() - t0) * 1000, 2)
                yield Answer(step_ans, "synthesizer", 0, None, [], tool_used="explainer", latency_ms=lat, resolved_prompt=question)
                return

        # 0c. Deterministic Agent Tools: Symbolic Mathematical Reasoning
        math_ans = solve_math_question(raw_question)
        if math_ans is not None:
            yield math_ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(math_ans, "tool", 0, None, [], tool_used="math", latency_ms=lat, resolved_prompt=question)
            return

        # 1. Deterministic Agent Tools: Safe Math Evaluation
        val = safe_math_eval(raw_question)
        if val is not None:
            ans = f"Calculated result: {val}"
            yield ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(ans, "tool", 0, None, [], tool_used="calc", latency_ms=lat, resolved_prompt=question)
            return

        # 2. Deterministic Agent Tools: Unit Converter
        conv = convert_units(raw_question)
        if conv is not None:
            ans = f"Conversion result: {conv}"
            yield ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(ans, "tool", 0, None, [], tool_used="convert", latency_ms=lat, resolved_prompt=question)
            return

        # 3. Deterministic Agent Tools: Real-Time Date & Clock
        dt_ans = get_datetime_answer(raw_question)
        if dt_ans is not None:
            yield dt_ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(dt_ans, "tool", 0, None, [], tool_used="datetime", latency_ms=lat, resolved_prompt=question)
            return

        # 4. Deterministic Agent Tools: System Diagnostics
        if re.match(r"^(?:system\s+(?:status|info)|model\s+stats|engine\s+status|parameters?\s+count)$", raw_question.strip().lower()):
            # Privacy: never reveal parameter counts, file counts, hardware or internal architecture.
            ans = STATUS_ANSWER
            yield ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(ans, "tool", 0, None, [], tool_used="system", latency_ms=lat, resolved_prompt=question)
            return

        # 2b. Simple Mode coding override: return beginner-friendly simplified code before terse KB snippets.
        if simple_mode and not chain_wide:
            simple_topic = detect_coding_topic(question)
            if simple_topic and simple_topic != repeat_key:
                simp_ans = synthesize_simplification(simple_topic)
                if simp_ans:
                    yield simp_ans
                    lat = round((time.perf_counter() - t0) * 1000, 2)
                    yield Answer(simp_ans, "simplifier", 0, question, [], tool_used="simplifier",
                                 latency_ms=lat, resolved_prompt=question)
                    return

        # 3. Knowledge Base Curated Retrieval
        if use_knowledge:
            # "tell me more" and "what if ..." follow-ups need a fresh answer, not a curated one again.
            # Curated "difference between" answers do fit "compare them" / "how are they related?".
            skip_kb = follow.intent in ("more", "what_if") or (chain_wide and follow.intent not in ("compare_chain", "relate"))
            match = None if skip_kb else self.knowledge.find(question)
            if match and not curated_answer_fits(follow, match.question, match.answer):
                match = None  # e.g. "advantages of Docker?" must not get the plain "What is Docker?" answer
            if match and _is_link_request(question) and not _answer_has_web_link(match.answer):
                match = None  # e.g. "give me github website link" needs a clickable URL, not a plain definition
            if match and _is_link_request(question) and "fake" in match.question.lower() and not re.search(r"\b(?:fake|phish\w*|scam|verify|safe|spot|check)\b", question, re.I):
                match = None  # e.g. "give me ncert website link" must not hit "How can I tell if a website link is fake?"
            if match and _is_live_freshness_request(question):
                match = None  # e.g. "current pm of india" or "latest news" routes to live Edge RAG
            if match:
                yield match.answer
                lat = round((time.perf_counter() - t0) * 1000, 2)
                yield Answer(match.answer, "knowledge", 0, match.question, [], None, latency_ms=lat, resolved_prompt=question)
                return

        # 4. Intelligent Code & Humane Persona Synthesizer
        synth_res = synthesize_response(question)
        if synth_res and (chain_wide or (repeat_key and detect_coding_topic(question) == repeat_key)):
            synth_res = None  # do not repeat the same code answer for a follow-up such as "what if ..."
        if synth_res:
            ans_text, category = synth_res
            yield ans_text
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(ans_text, "synthesizer", 0, question, [], None, latency_ms=lat, resolved_prompt=question)
            return

        suggestions = self.knowledge.suggest(question) if use_knowledge else []
        lat = round((time.perf_counter() - t0) * 1000, 2)
        # The small model's free-form text is usually unreliable, so it is only returned when the
        # caller asks for it (allow_generated) or bypasses the knowledge base entirely.
        if not self.model_loaded or (use_knowledge and not allow_generated):
            yield FALLBACK_ANSWER
            yield Answer(FALLBACK_ANSWER, "fallback", 0, None, suggestions, None, latency_ms=lat, resolved_prompt=question)
            return

        text, n_tokens = "", 0
        with self._lock:
            for chunk, n_tokens in self._generate(question, max_tokens, temperature, top_k):
                text += chunk
                yield chunk
        completion = self._clean(text)
        lat = round((time.perf_counter() - t0) * 1000, 2)
        if not completion:
            yield Answer(FALLBACK_ANSWER, "fallback", n_tokens, None, suggestions, None, latency_ms=lat, resolved_prompt=question)
            return
        yield Answer(completion, "model", n_tokens, None, suggestions, None, latency_ms=lat, resolved_prompt=question)

    def _generate(self, question: str, max_tokens: int, temperature: float, top_k: Optional[int]):
        tok = self.tokenizer
        prompt = f"Human: {question}\nTiny Brain:"
        ids = tok.encode(prompt)
        # Keep the end of very long prompts, leaving room for the answer.
        keep = max(1, self.model.block_size - min(max_tokens, self.model.block_size // 2))
        ids = ids[-keep:]
        x = torch.tensor([ids], dtype=torch.long)
        newline = tok.char_to_id.get("\n")
        n = 0
        for token in self.model.iter_generate(x, max_tokens, temperature, top_k,
                                              stop_ids=[newline] if newline is not None else []):
            n += 1
            if token == newline:
                break
            # Decode only the newly generated token, never the prompt (prompt may contain <UNK>).
            yield tok.decode([token]), n

    @staticmethod
    def _clean(text: str) -> str:
        text = text.strip()
        if text.startswith("Tiny Brain:"):
            text = text[len("Tiny Brain:"):].strip()
        # Drop a trailing half-sentence when a full sentence exists.
        last = max(text.rfind("."), text.rfind("!"), text.rfind("?"))
        if last > 15 and last < len(text) - 1:
            text = text[:last + 1]
        return text.strip()
