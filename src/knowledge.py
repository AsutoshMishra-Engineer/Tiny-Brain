# Tiny Brain Knowledge Engine
# Loads question/answer pairs from the corpus text files and finds the best answer for a
# question using TF-IDF similarity. Pure Python, no extra dependencies.

from array import array
import math
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from src.tokenizer import normalize_text as _to_ascii

# Optional fuzzy matching for typos ("binary serch", "pythn list"). Without rapidfuzz installed the
# knowledge base works exactly as before; the fuzzy rescue step is simply skipped.
try:
    from rapidfuzz import fuzz, process
    HAVE_RAPIDFUZZ = True
except ImportError:  # pragma: no cover - depends on the environment
    fuzz = process = None
    HAVE_RAPIDFUZZ = False

FUZZY_WORD_CUTOFF = 82       # fuzz.ratio for correcting one misspelled word to a corpus word
FUZZY_QUESTION_CUTOFF = 88   # fuzz.token_sort_ratio between whole (core) questions
_FUZZY_LEAD = re.compile(
    r"^(?:(?:what|who|how|why|when|where|which)\s+(?:is|are|was|were|do|does|did|can|should|to)\s+"
    r"(?:you\s+|i\s+|we\s+)?|explain\s+|define\s+|describe\s+|tell\s+me\s+about\s+)(?:an?\s+|the\s+)?")
_CODE_REQUEST_WORDS = {"write", "implement", "code", "program", "function", "script", "snippet", "generate"}
# Misspelled question words. They are short and very common, so they are fixed from a fixed list
# instead of by fuzzy scoring (which would also "correct" real short words).
_LEAD_TYPOS = {"waht": "what", "wat": "what", "wht": "what", "whta": "what", "hwat": "what",
               "hwo": "how", "hw": "how", "dose": "does", "deos": "does", "doe": "does",
               "expalin": "explain", "explian": "explain", "exlain": "explain", "defien": "define"}


def _fuzzy_core(norm: str) -> str:
    """'what is an eigenvalue' -> 'eigenvalue': drops the question lead so typos dominate the score."""
    return _FUZZY_LEAD.sub("", norm).strip()

HUMAN_PREFIX = "Human:"
BOT_PREFIX = "Tiny Brain:"

# Words that carry little meaning on their own.
STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "am", "do", "does", "did",
    "what", "whats", "which", "who", "whom", "how", "why", "when", "where", "can", "could",
    "would", "should", "will", "shall", "may", "might", "must", "i", "me", "my", "you", "your",
    "we", "our", "it", "its", "this", "that", "these", "those", "of", "in", "on", "at", "to",
    "for", "from", "by", "with", "about", "as", "and", "or", "but", "if", "so", "than", "then",
    "there", "here", "please", "tell", "explain", "describe", "define", "give", "know", "mean",
    "meant", "meaning", "some", "any", "much", "many", "very", "really", "just", "also", "like",
    "s", "t", "u", "ur", "pls", "plz", "kindly", "want", "need", "needed", "use", "used", "help", "let", "us",
    "vs", "versus", "difference", "between", "compare", "comparison", "work", "works",
}

# Common abbreviations and spellings mapped to one form, so "ml" matches "machine learning".
ALIASES = {
    # AI & ML
    "ai": "artificial intelligence", "ml": "machine learning", "dl": "deep learning",
    "nn": "neural network", "nns": "neural network", "llm": "large language model",
    "llms": "large language model", "rl": "reinforcement learning",
    "nlp": "natural language processing", "cnn": "convolutional neural network",
    "rnn": "recurrent neural network", "oop": "object oriented programming",
    "oops": "object oriented programming", "multihead": "multi head",
    "backprop": "backpropagation", "sgd": "stochastic gradient descent",
    "agi": "artificial general intelligence",
    # Programming & Web
    "js": "javascript", "py": "python", "maths": "math", "mathematics": "math",
    "api": "application programming interface", "rest": "representational state transfer",
    "crud": "create read update delete", "cors": "cross origin resource sharing",
    "jwt": "json web token", "grpc": "remote procedure call",
    "sse": "server sent event", "ws": "websocket",
    "gil": "global interpreter lock", "etl": "extract transform load",
    "elt": "extract load transform", "ssr": "server side rendering",
    "ssg": "static site generation", "isr": "incremental static regeneration",
    "dom": "document object model", "vdom": "virtual document object model",
    "webrtc": "web real time communication", "csp": "content security policy",
    "pwa": "progressive web app", "tdd": "test driven development",
    "di": "dependency injection", "e2e": "end to end",
    # Cloud & DevOps
    "k8s": "kubernetes", "iac": "infrastructure as code",
    "cicd": "continuous integration continuous deployment",
    "ci": "continuous integration", "cd": "continuous deployment",
    "aws": "amazon web services", "s3": "simple storage service",
    "ec2": "elastic compute cloud", "iam": "identity and access management",
    "vpc": "virtual private cloud",
    # Data Structures & Algorithms
    "dsa": "data structure algorithm", "dp": "dynamic programming",
    "dfs": "depth first search", "bfs": "breadth first search",
    "bst": "binary search tree", "avl": "adelson velsky landis",
    "fifo": "first in first out", "lifo": "last in first out", "lru": "least recently used",
    # Operating Systems
    "os": "operating system", "cpu": "central processing unit", "ram": "random access memory",
    "io": "input output", "ipc": "inter process communication",
    "fcfs": "first come first served", "sjf": "shortest job first", "rr": "round robin",
    # Databases
    "db": "database", "dbms": "database management system",
    "rdbms": "relational database management system",
    "sql": "structured query language", "nosql": "not only sql",
    "acid": "atomicity consistency isolation durability",
    # Networks & Protocols
    "tcp": "transmission control protocol", "udp": "user datagram protocol",
    "ip": "internet protocol", "mac": "media access control",
    "dns": "domain name system", "http": "hypertext transfer protocol",
    "https": "hypertext transfer protocol secure", "ssl": "secure sockets layer",
    "tls": "transport layer security", "lan": "local area network",
    "wan": "wide area network", "osi": "open systems interconnection",
    "vm": "virtual machine", "vms": "virtual machine",
    "hpa": "horizontal pod autoscaler", "3nf": "third normal form 3nf",
    "monolith": "monolithic",
    # India & Governance
    "goi": "government of india", "rti": "right to information", "upi": "unified payments interface",
    "ist": "indian standard time", "isro": "indian space research organisation",
    "rbi": "reserve bank of india", "sebi": "securities and exchange board of india",
    "gst": "goods and services tax", "dpdp": "digital personal data protection",
    "uidai": "unique identification authority of india",
    "epfo": "employees provident fund organisation",
    "ncert": "national council of educational research and training",
    "upsc": "union public service commission", "nep": "national education policy",
    "lac": "lakh", "lacs": "lakh",
    # General & Queries
    "usa": "united states", "uk": "united kingdom", "pm": "prime minister",
    "avoid": "prevent", "stop": "prevent", "made": "built", "created": "built",
    "create": "build", "developed": "built", "tips": "how", "tip": "how",
    "improve": "better",
}

GREETING_WORDS = {"hi", "hello", "hey", "heya", "hii", "yo", "sup", "hola", "namaste", "greetings", "howdy"}
GREETING_PHRASES = ("good morning", "good afternoon", "good evening")
THANKS_WORDS = {"thanks", "thank", "thx", "ty"}

PLACEHOLDER_RE = re.compile(r"\{(params|layers|heads|d_model|block_size|vocab_size)\}")


@dataclass
class QAPair:
    question: str
    answer: str
    source: str


@dataclass
class Match:
    answer: str
    question: str
    score: float


PHRASE_ALIASES = {
    "docker vs vm": "container virtual machine",
    "docker vs virtual machine": "container virtual machine",
    "linux file permissions": "chmod in linux",
    "file permissions in linux": "chmod in linux",
    "file permissions": "chmod",
    "file permission": "chmod",
    "how to study for exams": "prepare for exams",
    "study for exams": "prepare for exams",
    "transformer model": "transformer",
    "capital city": "capital",
    "mental health helpline": "tele manas mental health helpline",
    "cyber crime helpline": "national cyber crime helpline",
    "emergency numbers in india": "official emergency helpline numbers in india",
    "emergency number india": "official emergency helpline numbers in india",
}


def _damerau_levenshtein(s1: str, s2: str) -> int:
    """Distance between two strings, counting single-character edits and adjacent transpositions."""
    d = {}
    len1, len2 = len(s1), len(s2)
    for i in range(-1, len1 + 1):
        d[(i, -1)] = i + 1
    for j in range(-1, len2 + 1):
        d[(-1, j)] = j + 1
    for i in range(len1):
        for j in range(len2):
            cost = 0 if s1[i] == s2[j] else 1
            d[(i, j)] = min(d[(i - 1, j)] + 1, d[(i, j - 1)] + 1, d[(i - 1, j - 1)] + cost)
            if i > 0 and j > 0 and s1[i] == s2[j - 1] and s1[i - 1] == s2[j]:
                d[(i, j)] = min(d[(i, j)], d[(i - 2, j - 2)] + 1)
    return d[(len1 - 1, len2 - 1)]


def normalize_query(text: str) -> str:
    """Lowercase, ASCII-fold, collapse repeated letters ('hiiii' -> 'hi'), strip punctuation."""
    t = _to_ascii(text).lower()
    t = re.sub(r"(.)\1{2,}", r"\1", t)
    t = re.sub(r"\bc\+\+", "cpp", t)
    t = re.sub(r"\bc#", "csharp", t)
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    for phrase, repl in PHRASE_ALIASES.items():
        t = re.sub(r"\b" + re.escape(phrase) + r"\b", repl, t)
    return re.sub(r"\s+", " ", t).strip()


PROG_LANG_MAP = {
    "python": "python", "py": "python",
    "javascript": "javascript", "js": "javascript",
    "typescript": "typescript", "ts": "typescript",
    "cpp": "cpp", "c++": "cpp",
    "c": "c",
    "java": "java",
    "go": "go", "golang": "go",
    "rust": "rust", "rs": "rust",
    "sql": "sql",
    "bash": "bash", "shell": "bash", "sh": "bash",
}


def detect_prog_lang(text: str) -> Optional[str]:
    """Detects programming language from query or question, if explicitly specified."""
    t = text.lower()
    for alias, canonical in PROG_LANG_MAP.items():
        if re.search(r"\b" + re.escape(alias) + r"\b", t):
            return canonical
    return None


def normalize_code_intent(text: str) -> str:
    """Normalizes natural user code queries ('write python code for X' -> 'X in python')."""
    s = text.strip()
    pattern = r"^(?:can you\s+)?(?:please\s+)?(?:write|give me|show me|how to write|provide|generate|create)\s+(?:a\s+)?\b(python|javascript|js|c\+\+|cpp|c|java|go|golang|rust|rs|sql|bash|shell|typescript|ts|html|css)\b\s*(?:code|function|program|snippet|script|query)?\s*(?:for|to|of)?\s*"
    m = re.match(pattern, s, flags=re.I)
    if not m:
        pattern2 = r"^(?:can you\s+)?(?:please\s+)?(?:write|give me|show me|how to write|provide|generate|create)?\s*(?:a\s+)?\b(python|javascript|js|c\+\+|cpp|c|java|go|golang|rust|rs|sql|bash|shell|typescript|ts|html|css)\b\s+(?:code|function|program|snippet|script|query)\s*(?:for|to|of)?\s*"
        m = re.match(pattern2, s, flags=re.I)
    if m and m.end() > 0:
        lang = m.group(1)
        rest = s[m.end():].strip()
        if rest:
            if lang and not re.search(r"\b" + re.escape(lang) + r"\b", rest, re.I):
                return f"{rest} in {lang}"
            return rest
    return s


def _stem(word: str) -> str:
    """Tiny suffix stripper: 'networks' -> 'network', 'classes' -> 'class', 'learning' -> 'learn'."""
    if len(word) <= 3:
        return word
    if word.endswith("ies") and len(word) > 4:
        word = word[:-3] + "y"
    elif word.endswith(("sses", "xes", "ches", "shes")):
        word = word[:-2]
    elif word.endswith("s") and not word.endswith(("ss", "us", "is")):
        word = word[:-1]
    for suffix in ("ing", "ed"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)]
    return word


def _canonical(word: str) -> str:
    return "_".join(ALIASES.get(word, word).split())


# Multi-word terms collapsed into one token, e.g. "machine learning" and "ml" -> "machine_learning".
_PHRASES = sorted({v for v in ALIASES.values() if " " in v}, key=len, reverse=True)
_PHRASE_RE = re.compile(r"\b(" + "|".join(re.escape(p) for p in _PHRASES) + r")s?\b")


def tokenize(text: str) -> List[str]:
    t = _PHRASE_RE.sub(lambda m: m.group(1).replace(" ", "_"), normalize_query(text))
    words = [_canonical(w) for w in t.split()]
    return [_stem(w) for w in words if w not in STOP_WORDS]


def strip_role_prefixes(text: str) -> str:
    """If the text is a 'Human: ... / Tiny Brain: ...' transcript, return the last Human turn."""
    matches = re.findall(r"(?im)^\s*(?:human|student|user)\s*:\s*(.+)$", text)
    if matches:
        return matches[-1].strip()
    return text.strip()


def strip_leading_pleasantries(text: str) -> str:
    """'hi, what is backprop?' -> 'what is backprop?'. Returns '' if the text is only a greeting."""
    words = normalize_query(text).split()
    i = 0
    while i < len(words):
        two = " ".join(words[i:i + 2])
        if two in GREETING_PHRASES:
            i += 2
        elif words[i] in GREETING_WORDS or words[i] in {"there", "tiny", "brain", "bro", "buddy", "friend"}:
            i += 1
        else:
            break
    return " ".join(words[i:])


def parse_corpus_text(text: str, source: str = "") -> List[QAPair]:
    """Extract every 'Human:' line that is directly followed by a 'Tiny Brain:' line."""
    pairs = []
    lines = [ln.strip() for ln in text.splitlines()]
    for i in range(len(lines) - 1):
        if lines[i].startswith(HUMAN_PREFIX) and lines[i + 1].startswith(BOT_PREFIX):
            q = lines[i][len(HUMAN_PREFIX):].strip()
            a = lines[i + 1][len(BOT_PREFIX):].strip()
            if q and a:
                pairs.append(QAPair(q, a, source))
    return pairs


def load_corpus_files(corpus_dir: Path) -> List[Tuple[str, str]]:
    """Return (filename, text) for every .txt file in corpus_dir and its subfolders, sorted deterministically."""
    corpus_dir = Path(corpus_dir)
    if corpus_dir.is_file():
        return [(corpus_dir.name, corpus_dir.read_text(encoding="utf-8"))]
    files = sorted(corpus_dir.rglob("*.txt"), key=lambda p: p.as_posix())
    return [(p.relative_to(corpus_dir).as_posix(), p.read_text(encoding="utf-8")) for p in files]


class KnowledgeBase:
    """TF-IDF retrieval over corpus questions (and, with lower weight, answers)."""

    def __init__(self, pairs: List[QAPair], facts: Optional[Dict[str, object]] = None,
                 threshold: float = 0.5, suggest_threshold: float = 0.2, min_coverage: float = 0.6):
        self.pairs = pairs
        self.facts = facts or {}
        self.threshold = threshold
        self.min_coverage = min_coverage
        self.suggest_threshold = suggest_threshold

        # Exact lookup on the normalized question (handles "how are you", which is all stop words).
        self.exact: Dict[str, int] = {}
        for i, p in enumerate(pairs):
            self.exact[normalize_query(p.question)] = i

        q_tokens = [[sys.intern(t) for t in tokenize(p.question)] for p in pairs]
        a_tokens = [[sys.intern(t) for t in tokenize(p.answer)] for p in pairs]
        df = Counter()
        for toks in q_tokens:
            df.update(set(toks))
        for toks in a_tokens:
            df.update(set(toks))
        self.n_docs = max(1, 2 * len(pairs))
        self.word_df = df
        self.idf = {sys.intern(t): math.log((self.n_docs + 1) / (c + 1)) + 1.0 for t, c in df.items()}
        # Words never seen in the corpus get the highest weight: "capital of brazil" must not
        # match "capital of india" just because "brazil" is unknown.
        self.unseen_idf = math.log(self.n_docs + 1) + 1.0
        self.q_vecs = [self._vector(t) for t in q_tokens]
        self.a_vecs = [self._vector(t) for t in a_tokens]
        postings: Dict[str, array] = {}
        for i, (qv, av) in enumerate(zip(self.q_vecs, self.a_vecs)):
            for t in qv.keys() | av.keys():
                arr = postings.get(t)
                if arr is None:
                    arr = array("I")
                    postings[t] = arr
                arr.append(i)
        self._postings = postings
        self._words_by_len: Dict[int, List[str]] = defaultdict(list)
        for w in self.idf.keys():
            self._words_by_len[len(w)].append(w)
        # Words that appear on their own somewhere in the corpus. A joined compound that is also such
        # a word (code like "c.lock" makes "clock", "sub-array" makes "subarray") is not rewritten,
        # because the plain word is already a valid term.
        plain_words = set()
        for p in pairs:
            for text in (p.question, p.answer):
                plain_words.update(re.findall(r"(?<![\w./-])[a-z0-9]+(?![\w/-]|\.\w)", text.lower()))
        self.compounds: Dict[str, str] = {}
        for p in pairs:
            for text in (p.question, p.answer):
                for match in re.finditer(r"\b([a-zA-Z0-9]+(?:[\/\.-][a-zA-Z0-9]+)+)\b", text):
                    raw = match.group(1)
                    parts = re.split(r"[\/\.-]", raw)
                    joined = "".join(parts).lower()
                    split = " ".join(parts).lower()
                    if len(joined) >= 3 and joined != split and joined not in plain_words:
                        self.compounds[joined] = split
        # Question "cores" for whole-question fuzzy matching (first pair wins for duplicates).
        self._fuzzy_cores: List[str] = []
        self._fuzzy_idx: List[int] = []
        seen_cores = set()
        for i, p in enumerate(pairs):
            core = _fuzzy_core(normalize_query(p.question))
            if len(core.split()) >= 2 and core not in seen_cores:
                seen_cores.add(core)
                self._fuzzy_cores.append(core)
                self._fuzzy_idx.append(i)

    @classmethod
    def from_directory(cls, corpus_dir, facts=None, **kwargs) -> "KnowledgeBase":
        pairs = []
        for name, text in load_corpus_files(Path(corpus_dir)):
            pairs.extend(parse_corpus_text(text, name))
        return cls(pairs, facts=facts, **kwargs)

    def _vector(self, tokens: List[str]) -> Dict[str, float]:
        counts = Counter(tokens)
        vec = {t: (1 + math.log(c)) * self.idf.get(t, self.unseen_idf) for t, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {sys.intern(t): v / norm for t, v in vec.items()}

    @staticmethod
    def _cosine(a: Dict[str, float], b: Dict[str, float]) -> float:
        if len(a) > len(b):
            a, b = b, a
        return sum(v * b.get(t, 0.0) for t, v in a.items())

    def _is_compatible(self, query: str, idx: int) -> bool:
        cand_q = self.pairs[idx].question
        # 1. Programming language compatibility
        q_lang = detect_prog_lang(query)
        if q_lang:
            cand_lang = detect_prog_lang(cand_q)
            if not cand_lang and "```" in self.pairs[idx].answer:
                m_code = re.search(r"```([a-zA-Z0-9_+-]+)", self.pairs[idx].answer)
                if m_code:
                    cand_lang = detect_prog_lang(m_code.group(1))
            if cand_lang and cand_lang != q_lang:
                return False

        # 2. Key data structure compatibility
        ds_types = ["linked list", "string", "array", "tree", "graph", "matrix", "stack", "queue"]
        q_lower = query.lower()
        c_lower = cand_q.lower()
        q_ds = [d for d in ds_types if d in q_lower]
        c_ds = [d for d in ds_types if d in c_lower]
        if q_ds and c_ds and not any(d in c_ds for d in q_ds):
            return False

        return True

    def _coverage(self, query: str, i: int) -> float:
        """Share of the query's weight whose words appear in pair i (question or answer)."""
        q_vec = self._vector(tokenize(query))
        total = sum(q_vec.values()) or 1.0
        qv, av = self.q_vecs[i], self.a_vecs[i]
        return sum(v for t, v in q_vec.items() if t in qv or t in av) / total

    def fill_facts(self, answer: str) -> str:
        return PLACEHOLDER_RE.sub(lambda m: str(self.facts.get(m.group(1), m.group(0))), answer)

    def rank(self, query: str, k: int = 5) -> List[Tuple[float, int]]:
        q_vec = self._vector(tokenize(query))
        if not q_vec:
            return []
        cands = set()
        postings = self._postings
        for t in q_vec:
            arr = postings.get(t)
            if arr is not None:
                cands.update(arr)
        scored = []
        q_vecs, a_vecs = self.q_vecs, self.a_vecs
        for i in cands:
            s = 0.8 * self._cosine(q_vec, q_vecs[i]) + 0.2 * self._cosine(q_vec, a_vecs[i])
            if s > 0:
                scored.append((s, i))
        scored.sort(reverse=True)
        return scored[:k]

    def _match(self, i: int, score: float) -> Match:
        p = self.pairs[i]
        return Match(self.fill_facts(p.answer), p.question, score)

    def find(self, text: str) -> Optional[Match]:
        """Best answer for the user's message, or None if nothing is a confident match."""
        question = strip_role_prefixes(text)
        norm = normalize_query(question)
        if not norm:
            return None

        # Check code intent normalization (e.g. 'write python code for X' -> 'X in python')
        code_norm = normalize_code_intent(question)
        if code_norm != question:
            code_norm_q = normalize_query(code_norm)
            if code_norm_q in self.exact:
                return self._match(self.exact[code_norm_q], 1.0)
            question = code_norm
            norm = code_norm_q

        # An exact question wins before any compound rewriting ("clock" must not become "c lock").
        if norm in self.exact:
            return self._match(self.exact[norm], 1.0)

        # Expand joined hyphenated/slash/dot compounds (e.g. "semisupervised" -> "semi supervised")
        words = norm.split()
        if any(w in self.compounds for w in words):
            question = " ".join(self.compounds.get(w, w) for w in words)
            norm = normalize_query(question)
        if norm in self.exact:
            return self._match(self.exact[norm], 1.0)

        rest = strip_leading_pleasantries(question)
        if not rest:  # the message was only a greeting
            return self._match(self.exact["hi"], 1.0) if "hi" in self.exact else None
        if rest != norm and rest in self.exact:
            return self._match(self.exact[rest], 1.0)

        ranked = self.rank(rest, k=5)
        for score, idx in ranked:
            if not self._is_compatible(text, idx):
                continue
            if score >= self.threshold and self._coverage(rest, idx) >= self.min_coverage:
                return self._match(idx, score)

        # For short queries (1-3 tokens), accept if top result has 1.0 coverage and is clearly ahead
        tokens = tokenize(rest)
        if 1 <= len(tokens) <= 3 and ranked:
            top_score, top_idx = ranked[0]
            if self._is_compatible(text, top_idx):
                top_cov = self._coverage(rest, top_idx)
                second_score = ranked[1][0] if len(ranked) > 1 else 0.0
                if top_cov >= 1.0 and top_score >= 0.35 and (top_score - second_score >= 0.10 or top_score >= 1.5 * second_score):
                    return self._match(top_idx, top_score)

        # Typo tolerance: if an unknown token (len >= 5) has edit distance 1 to a known corpus word, try correcting it
        if tokens:
            changed = False
            new_tokens = []
            for t in tokens:
                if t not in self.idf and len(t) >= 5:
                    cands = []
                    for length in (len(t) - 1, len(t), len(t) + 1):
                        cands.extend(self._words_by_len.get(length, []))
                    matches = [c for c in cands if _damerau_levenshtein(t, c) == 1]
                    if len(matches) == 1:
                        new_tokens.append(matches[0])
                        changed = True
                        continue
                    if len(matches) > 1:
                        # If one candidate dominates corpus frequency (e.g. "docker" df=41 vs "dock" df=1), ignore noise words.
                        by_df = sorted(matches, key=lambda c: self.word_df.get(c, 0), reverse=True)
                        if self.word_df.get(by_df[0], 0) >= 10 * max(1, self.word_df.get(by_df[1], 0)):
                            new_tokens.append(by_df[0])
                            changed = True
                            continue
                new_tokens.append(t)
            if changed:
                corrected = " ".join(new_tokens)
                corr_ranked = self.rank(corrected, k=5)
                if corr_ranked:
                    c_score, c_idx = corr_ranked[0]
                    c_cov = self._coverage(corrected, c_idx)
                    second_c = corr_ranked[1][0] if len(corr_ranked) > 1 else 0.0
                    if self._is_compatible(text, c_idx) and (
                        (c_score >= self.threshold and c_cov >= self.min_coverage) or (
                            1 <= len(new_tokens) <= 3 and c_cov >= 1.0 and c_score >= 0.35 and (
                                c_score - second_c >= 0.10 or c_score >= 1.5 * second_c
                            )
                        )
                    ):
                        return self._match(c_idx, c_score)

        fuzzy = self._fuzzy_find(rest, text)
        if fuzzy:
            return fuzzy

        words = set(rest.split())
        if words & THANKS_WORDS and words <= THANKS_WORDS | {"you", "so", "much", "a", "lot", "very"}:
            return self._match(self.exact["thanks"], 1.0) if "thanks" in self.exact else None
        return None

    def _confident(self, query: str, text: str) -> Optional[Match]:
        """The same acceptance rule as the main TF-IDF path, applied to a corrected query."""
        ranked = self.rank(query, k=5)
        if not ranked:
            return None
        n_tokens = len(tokenize(query))
        score, idx = ranked[0]
        second = ranked[1][0] if len(ranked) > 1 else 0.0
        if not self._is_compatible(text, idx):
            return None
        cov = self._coverage(query, idx)
        if (score >= self.threshold and cov >= self.min_coverage) or (
                1 <= n_tokens <= 3 and cov >= 1.0 and score >= 0.35
                and (score - second >= 0.10 or score >= 1.5 * second)):
            return self._match(idx, score)
        return None

    def _fuzzy_find(self, rest: str, text: str) -> Optional[Match]:
        """Typo rescue with rapidfuzz, used only when TF-IDF found no confident match.

        1. Correct each unknown word (5+ letters) to its closest corpus word if the match is strong
           (fuzz.ratio >= FUZZY_WORD_CUTOFF) and unambiguous, then re-apply the normal acceptance rule.
        2. Otherwise compare the whole question, without its "what is" lead, with every corpus
           question using fuzz.token_sort_ratio >= FUZZY_QUESTION_CUTOFF.
        Greetings, very short messages and code-writing requests are never fuzzy-matched.
        """
        if not HAVE_RAPIDFUZZ:
            return None
        norm = normalize_query(rest)
        words = norm.split()
        if not words or set(words) & _CODE_REQUEST_WORDS:
            return None
        if set(words) <= GREETING_WORDS | THANKS_WORDS | STOP_WORDS:
            return None

        # 0. Misspelled question words: "waht is binary search" -> "what is binary search".
        if any(w in _LEAD_TYPOS for w in words):
            words = [_LEAD_TYPOS.get(w, w) for w in words]
            norm = " ".join(words)
            rest = norm
            if norm in self.exact:
                return self._match(self.exact[norm], 1.0)
            m = self._confident(rest, text)
            if m:
                return m

        # 1. Word-level correction.
        tokens = tokenize(rest)
        vocab = list(self.idf.keys())
        corrected, changed = [], False
        for t in tokens:
            if t not in self.idf and len(t) >= 5 and t.isalpha():
                best = process.extract(t, vocab, scorer=fuzz.ratio, limit=5, score_cutoff=FUZZY_WORD_CUTOFF)
                if best and (len(best) == 1 or best[0][1] - best[1][1] >= 3):
                    corrected.append(best[0][0])
                    changed = True
                    continue
                if best and len(best) >= 2:
                    by_df = sorted(best, key=lambda x: (x[1] + 1.5 * math.log1p(self.word_df.get(x[0], 0))), reverse=True)
                    if self.word_df.get(by_df[0][0], 0) >= 3 * max(1, self.word_df.get(by_df[1][0], 0)):
                        corrected.append(by_df[0][0])
                        changed = True
                        continue
            corrected.append(t)
        if changed:
            m = self._confident(" ".join(corrected), text)
            if m:
                return m

        # 2. Whole-question match on the question core.
        core = _fuzzy_core(norm)
        if len(core) < 8 or len(core.split()) < 2 or not self._fuzzy_cores:
            return None
        hit = process.extractOne(core, self._fuzzy_cores, scorer=fuzz.token_sort_ratio,
                                 score_cutoff=FUZZY_QUESTION_CUTOFF)
        if hit:
            idx = self._fuzzy_idx[hit[2]]
            if self._is_compatible(text, idx):
                return self._match(idx, round(hit[1] / 100.0, 3))
        return None

    def suggest(self, text: str, k: int = 3) -> List[str]:
        """Related questions from the knowledge base, for when there is no confident match."""
        rest = strip_leading_pleasantries(strip_role_prefixes(text))
        seen, out = set(), []
        for score, i in self.rank(rest, k=10):
            q = self.pairs[i].question
            if score >= self.suggest_threshold and q.lower() not in seen:
                seen.add(q.lower())
                out.append(q)
            if len(out) == k:
                break
        return out
