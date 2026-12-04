# Tiny Brains conversation chaining.
# Every follow-up in a chat is read in the context of the current topic, until the user ends the
# chat ("end chat", "new topic", "that's all", "bye", ...). Short follow-ups such as "advantages?",
# "give an example", "how is it different from UDP?" or "what about PACELC?" are rewritten into
# complete questions about the active subject, and theory / code topics answer them directly from
# the matching section of their own content.
import re
from dataclasses import dataclass, field
from typing import List, Optional

from src.backup_solutions import BACKUP_SOLUTIONS
from src.reasoning import CODE_WHY, is_why_request
from src.synthesizer import SOLUTIONS, detect_coding_topic, synthesize_code_for_topic
from src.theory import THEORY_TOPICS, detect_theory_answer, detect_theory_topic, is_simpler_request

# ---------------------------------------------------------------- ending a chat

_END = r"(?:\s+(?:please|now|thanks|thank\s+you))*\s*[.!?]*\s*$"
TERMINATE = re.compile(
    r"^(?:ok(?:ay)?\s*,?\s*|please\s+|(?:just|let'?s|lets)\s+)?(?:"
    r"(?:end|finish|close|stop|reset|clear|exit|quit)\s+(?:the\s+|this\s+|my\s+)?(?:chat|task|conversation|topic|session|context)"
    # Casual topic drops: "drop the chat", "drop it", "leave this topic", "leave it", "skip this topic".
    r"|(?:drop|leave|skip|forget|scrap)\s+(?:it|this|that|(?:the\s+|this\s+|that\s+)?(?:chat|topic|conversation|subject|one))"
    r"|(?:new|another|different|fresh)\s+(?:chat|topic|conversation|subject)"
    r"|(?:change|switch)\s+(?:the\s+)?(?:topic|subject)"
    r"|(?:let'?s\s+|lets\s+)?(?:start\s+(?:over|fresh|again)|move\s+on|talk\s+about\s+something\s+else)"
    r"|(?:that'?s|that\s+is|thats)\s+(?:all|it|enough)(?:\s+for\s+(?:now|today))?"
    r"|(?:i'?m|i\s+am)\s+(?:done|finished)"
    r"|(?:thanks?|thank\s+you)(?:\s+(?:so\s+much|a\s+lot))?\s*,?\s*(?:that'?s\s+all|bye|goodbye|i'?m\s+done)"
    r"|bye|bye\s+bye|goodbye|good\s+bye|goodbye\s+for\s+now|see\s+you(?:\s+later)?|stop|done|exit|quit|reset"
    r"|(?:ok(?:ay)?|alright|thanks?|thank\s+you)\s*,?\s*(?:bye|goodbye)"
    r")" + _END,
    re.I,
)


def is_terminate(text: str) -> bool:
    """True when the message ends the current chat topic."""
    return bool(TERMINATE.match((text or "").strip()))


def since_last_reset(history: Optional[List[dict]]) -> List[dict]:
    """The part of the history after the most recent "end chat" message."""
    turns = list(history or [])
    for i in range(len(turns) - 1, -1, -1):
        if turns[i].get("role") == "user" and is_terminate(turns[i].get("content", "")):
            rest = turns[i + 1:]
            if rest and rest[0].get("role") != "user":
                rest = rest[1:]  # the "Task ended" reply itself
            return rest
    return turns


# ---------------------------------------------------------------- recognising generated answers

_CODE_ANSWER_HEADINGS = ("### Intuition & Approach: ", "### Simplified Beginner Version: ",
                         "### Step-by-Step Logic Walkthrough: ", "### Why It Works: ")


def detect_code_answer(text: str) -> Optional[str]:
    """Topic key of a generated code answer, recognised by its first heading line."""
    first = (text or "").lstrip().split("\n", 1)[0].strip()
    titles = []
    for prefix in _CODE_ANSWER_HEADINGS:
        if first.startswith(prefix):
            titles.append(first[len(prefix):].strip())
    if first.startswith("### ") and ": " in first:  # follow-up answers: "### <title>: Complexity"
        titles.append(first[4:].rsplit(": ", 1)[0].strip())
    for title in titles:
        for key, entry in SOLUTIONS.items():
            if entry.get("title") == title:
                return key
    return None


# ---------------------------------------------------------------- follow-up intents

_LEAD = (r"^(?:(?:and|also|so|ok|okay|then|but|now|alright)\s*,?\s+)*"
         r"(?:what\s+(?:are|is|were|was)\s+|what'?re\s+|tell\s+me\s+(?:about\s+)?|list\s+|give\s+(?:me\s+)?|show\s+(?:me\s+)?|"
         r"any\s+|can\s+you\s+(?:give|show|tell|explain|list)\s+(?:me\s+)?(?:about\s+)?|could\s+you\s+(?:give|show|tell|explain)\s+(?:me\s+)?|"
         r"explain\s+|i\s+want\s+(?:an?\s+|the\s+)?)?"
         r"(?:the\s+|its\s+|their\s+|some\s+|an?\s+|more\s+)?")
_TAIL = r"(?:\s+(?:of|for|in|about|with)\s+(?:it|this|that|them|these|those|this\s+one))?(?:\s+please)?\s*[.!?]*\s*$"

# (intent, pattern for the aspect, question template). Order matters: the first match wins.
_ASPECTS = [
    ("pros_cons", r"pros\s+and\s+cons|advantages\s+and\s+disadvantages", "What are the pros and cons of {S}?"),
    ("advantages", r"advantages?|benefits?|pros|strengths?|merits?|why\s+(?:should\s+i\s+)?use\s+(?:it|this|that)",
     "What are the advantages of {S}?"),
    ("disadvantages", r"disadvantages?|drawbacks?|cons|downsides?|weakness(?:es)?|demerits?",
     "What are the disadvantages of {S}?"),
    ("limitations", r"limitations?|when\s+(?:does\s+it\s+|it\s+)?(?:fail|fails|not\s+work|break)",
     "What are the limitations of {S}?"),
    ("example", r"(?:real[\s-]+(?:world|life)\s+|practical\s+|simple\s+|worked\s+|another\s+)?examples?|for\s+example|example\s+(?:problem|question)s?",
     "Give an example of {S}."),
    ("applications", r"applications?|uses|use\s+cases?|usage|where\s+(?:is\s+it|it\s+is|are\s+they|is\s+this)\s+used",
     "What are the applications of {S}?"),
    ("formula", r"formulas?|equations?|formulae", "What is the formula for {S}?"),
    ("how_works", r"how\s+(?:does|do)\s+(?:it|this|that|they)\s+work|working(?:\s+principle)?|how\s+it\s+works|mechanism",
     "How does {S} work?"),
    ("complexity", r"(?:(?:time|space|time\s+and\s+space)\s+)?complexit(?:y|ies)|big\s*o|running\s+time|how\s+fast\s+is\s+(?:it|this)",
     "What is the time complexity of {S}?"),
    ("another_approach", r"(?:another|alternative|different|other|second)\s+(?:approach|way|method|solution)s?|approach\s+2",
     "Show another approach for {S}."),
    ("history", r"who\s+(?:invented|discovered|created|developed|proposed|made)\s+(?:it|this|that|them)|history|origin",
     "What is the history of {S}?"),
    ("install", r"how\s+(?:do|can|should)\s+(?:i|we|you)\s+(?:install|set\s+up|setup)\s+(?:it|this|that)|installation|"
                r"how\s+to\s+(?:install|set\s+up|setup)(?:\s+it)?",
     "How do I install {S}?"),
    ("apply", r"how\s+(?:do|can|should)\s+(?:i|we|you)\s+(?:apply|register|enroll|enrol)(?:\s+(?:for|in|to)\s+(?:it|this|that))?|"
              r"how\s+to\s+(?:apply|register|enroll|enrol)(?:\s+(?:for|in)\s+(?:it|this|that))?|"
              r"(?:application|registration)\s+(?:process|steps)",
     "How do I apply for {S}?"),
    ("eligibility", r"(?:who\s+is\s+)?eligib(?:le|ility)(?:\s+(?:criteria|rules))?(?:\s+for\s+(?:it|this|that))?",
     "Who is eligible for {S}?"),
    ("features", r"(?:key|main|important)\s+(?:features?|highlights?|points?)|features?",
     "What are the key features of {S}?"),
    ("portal", r"(?:official\s+)?(?:website|portal|link|helpline(?:\s+number)?)",
     "What is the official portal or helpline for {S}?"),
    ("more", r"more|more\s+(?:details?|info(?:rmation)?)|details?|in\s+detail|elaborate|go\s+deeper|explain\s+(?:it\s+|this\s+)?(?:further|more|in\s+detail)|"
             r"continue|keep\s+going|what\s+else|anything\s+else",
     "Explain {S} in more detail."),
]
_ASPECT_RES = [(name, re.compile(_LEAD + r"(?:" + pat + r")" + _TAIL, re.I), tmpl) for name, pat, tmpl in _ASPECTS]

_DIFFERENCE = re.compile(
    r"^(?:(?:and|also|so|ok|okay|but)\s*,?\s+)*(?:"
    r"how\s+(?:is|are|does|do)\s+(?:it|this|that|they|these)\s+(?:different|differ)\s+(?:from|to|than|with)"
    r"|(?:what(?:'s|\s+is)\s+the\s+)?differences?\s+(?:from|with|to|between\s+(?:it|this|that|them)\s+and)"
    r"|(?:how\s+does\s+(?:it|this)\s+)?compare[sd]?\s+(?:it\s+|this\s+)?(?:to|with|against)"
    r"|(?:it\s+|this\s+)?(?:vs\.?|versus)"
    r"|is\s+(?:it|this|that)\s+(?:better|worse|faster|slower)\s+than"
    r")\s+(?P<x>.+?)\s*[.!?]*\s*$",
    re.I,
)
_ABOUT = re.compile(r"^(?:(?:and|so|ok|okay|but)\s*,?\s+)*(?:what|how)\s+about\s+(?P<x>.+?)\s*[.!?]*\s*$", re.I)
_AND_X = re.compile(r"^(?:and|also)\s+(?!(?:what|how|why|who|when|where|explain|tell|show|give|write|define|describe|"
                    r"can|could|is|are|do|does|list|please)\b)(?P<x>[a-z0-9][a-z0-9 +#./-]{0,40}?)\s*\??\s*$", re.I)
_LANGS = r"(?:python|javascript|js|java|c\+\+|cpp|c|go|golang|rust|typescript|ts|kotlin|swift|ruby|php|c#|csharp)"
_LANG_SWITCH = re.compile(
    r"^(?:(?:and|now|ok|okay|also)\s*,?\s+)?(?:(?:convert|translate|switch|change|rewrite)\s+(?:it\s+|this\s+|that\s+|the\s+code\s+)?(?:to|into)|"
    r"(?:show|write|do|give)\s+(?:me\s+)?(?:it\s+|this\s+|that\s+|the\s+code\s+)?in|in|same\s+in|now\s+in|using)\s+"
    + _LANGS + r"(?:\s+please)?\s*[.!?]*\s*$", re.I)
# Requests about the previous answer itself, handled by their own handlers (simplify, why, step by step).
_META = re.compile(r"\b(?:simplif\w*|simpler|step\s+by\s+step|line\s+by\s+line|walk\s+me\s+through|explain\s+the\s+logic|"
                   r"don'?t\s+understand|not\s+clear|confused)\b", re.I)
_WHAT_IF = re.compile(r"^(?:(?:and|but|so)\s+)?(?:what\s+(?:if|happens\s+(?:if|when))|what\s+would\s+happen\s+if|suppose|assume)\b", re.I)
_PRONOUN = re.compile(r"\b(?:it|its|this|that|they|them|these|those)\b", re.I)

# Broad research follow-ups about the whole chain. They are resolved against the root question
# (the anchor) as well as the latest sub-topic, so a long research chat keeps its thread.
_RLEAD = r"^(?:(?:and|also|so|ok|okay|now|alright|finally)\s*,?\s+)*(?:(?:can|could)\s+you\s+|please\s+)?"
_REND = r"(?:\s+please)?\s*[.!?]*\s*$"
_RESEARCH = [
    ("summary", re.compile(_RLEAD + r"(?:summar(?:y|ize|ise)|give\s+(?:me\s+)?a\s+(?:summary|recap|overview)|recap|overview|"
                           r"sum\s+(?:it|this|everything)\s+up|wrap\s+(?:it\s+)?up)"
                           r"(?:\s+(?:of\s+)?(?:it|this|everything|it\s+all|all\s+of\s+(?:it|this)|"
                           r"the\s+(?:whole\s+)?(?:topic|discussion|chat|conversation)))?" + _REND, re.I)),
    ("compare_chain", re.compile(_RLEAD + r"compare\s+(?:them|both|the\s+two|these)(?:\s+(?:together|for\s+me))?" + _REND, re.I)),
    ("relate", re.compile(_RLEAD + r"how\s+(?:is|are|does|do)\s+(?:it|this|that|they|these|both|the\s+two)\s+"
                          r"(?:relate[ds]?|connect(?:ed|s)?|link(?:ed|s)?)(?:\s+(?:to|with)\s+(?:each\s+other|one\s+another))?" + _REND, re.I)),
    ("latest", re.compile(_RLEAD + r"(?:what\s+(?:are|is)\s+(?:the\s+)?)?(?:latest|recent|current|new(?:est)?)\s+"
                          r"(?:developments?|research|trends?|advances?|updates?)(?:\s+(?:in|on)\s+(?:it|this|that|them))?" + _REND, re.I)),
    ("research", re.compile(_RLEAD + r"(?:research(?:\s+(?:it|this|that|more|further))?|dig\s+deeper|deep\s+dive|"
                            r"(?:what\s+are\s+the\s+)?(?:key|main)\s+(?:points|takeaways|ideas)|the\s+big\s+picture|"
                            r"why\s+does\s+(?:it|this|that)\s+matter|(?:what\s+are\s+the\s+)?open\s+(?:problems|questions))" + _REND, re.I)),
]
RESEARCH_INTENTS = {name for name, _ in _RESEARCH}


def _research_match(text: str) -> Optional[str]:
    for name, rx in _RESEARCH:
        if rx.match(text):
            return name
    return None
_OWN_SUBJECT_HINT = re.compile(r"\b(?:what|who|how|why|explain|define|describe|tell\s+me\s+about)\b", re.I)

# Aspect intents that carry over to a new subject in "what about X?" ("advantages of TCP" -> "what about UDP?").
_CARRY_OVER = {"advantages", "disadvantages", "pros_cons", "limitations", "applications", "complexity", "history", "install", "apply", "eligibility", "features", "portal"}

# Words a curated (knowledge-base) answer must mention to count as answering an aspect question.
ASPECT_WORDS = {
    "advantages": ("advantage", "benefit", "pros", "why use", "strength"),
    "disadvantages": ("disadvantage", "drawback", "cons", "downside", "weakness"),
    "pros_cons": ("pros", "advantage", "trade"),
    "limitations": ("limitation", "limit", "fail", "drawback"),
    "applications": ("application", "use case", "used", "uses"),
    "history": ("invent", "discover", "history", "creat", "propos", "made", "develop", "found", "who"),
    "install": ("install", "set up", "setup"),
    "example": ("example",),
    "formula": ("formula", "equation"),
}

_LANG_SUFFIX = re.compile(r"\s+(?:in|using|with)\s+(?:python|javascript|js|java|c\+\+|cpp|c|go|golang|rust|"
                          r"typescript|ts|kotlin|swift|ruby|php|c#|csharp|sql|bash)\b.*$", re.I)
_QUESTION_LEAD = re.compile(
    r"^(?:(?:please|hey|hi|ok|okay)\s*,?\s+)?(?:(?:can|could|would)\s+you\s+)?(?:please\s+)?"
    r"(?:what\s+(?:is|are|was|were|do\s+you\s+know\s+about)|what'?s|who\s+(?:is|was|are)|explain|define|describe|"
    r"tell\s+me\s+(?:about|what)|teach\s+me(?:\s+about)?|i\s+want\s+to\s+(?:know|learn)(?:\s+about)?|"
    r"how\s+(?:does|do|did|is|are)|how\s+to\s+(?:use|implement|write|solve|code|build|make|create)?|"
    r"write(?:\s+(?:a|an|the))?(?:\s+(?:program|code|function))?(?:\s+(?:for|to))?|implement|solve|show\s+me|give\s+me|"
    r"meaning\s+of|definition\s+of|introduction\s+to|basics\s+of)\s+",
    re.I,
)


@dataclass
class Context:
    subject: str = ""                 # plain-words subject, e.g. "TCP", "the CAP theorem"
    kind: Optional[str] = None        # "theory" | "code" | None (curated answer or unknown)
    key: Optional[str] = None         # THEORY_TOPICS or SOLUTIONS key when known
    intent: Optional[str] = None      # intent of the latest follow-up
    lang: str = "python"              # language of the latest code answer
    last_answer: str = ""             # the latest assistant reply
    anchor: str = ""                  # subject of the root question of this chain (since the last reset)


@dataclass
class Resolution:
    question: str                     # the full question to answer
    is_follow_up: bool = False
    intent: Optional[str] = None
    subject: str = ""
    other: str = ""                   # the second subject in "difference" / "about" follow-ups
    words: List[str] = field(default_factory=list)


def _template_re(template: str):
    pattern = re.escape(template.rstrip("?.")).replace(re.escape("{S}"), r"(?P<s>.+?)")
    return re.compile(r"^" + pattern + r"\s*[?.!]*\s*$", re.I)


# Rewritten follow-ups are stored in the chat history, so their subject must be readable again:
# "What are the advantages of TCP?" -> "TCP".
_REWRITTEN = [_template_re(tmpl) for _, _, tmpl in _ASPECTS] + [
    re.compile(r"^What is the difference between (?P<s>.+?) and .+?\s*[?.!]*\s*$", re.I),
    re.compile(r"^In (?P<s>.+?): .+$", re.I),
]


def extract_subject(question: str) -> str:
    """The subject of a standalone question: "What is the CAP theorem?" -> "the CAP theorem"."""
    for rx in _REWRITTEN:
        m = rx.match((question or "").strip())
        if m:
            return re.sub(r"^(?:a|an)\s+", "", m.group("s").strip(), flags=re.I)
    s = (question or "").strip().rstrip("?.! ")
    s = _QUESTION_LEAD.sub("", s, count=1)
    s = re.sub(r"^(?:the\s+)?differences?\s+between\s+", "", s, flags=re.I)
    s = re.sub(r"\s+(?:work|works|working)$", "", s, flags=re.I)
    s = _LANG_SUFFIX.sub("", s)
    s = re.sub(r"\s+(?:code|program|algorithm|problem|in\s+simple\s+(?:words|terms))$", "", s, flags=re.I)
    s = re.sub(r"^(?:a|an)\s+", "", s, flags=re.I)
    return s.strip(" ,")


def _topic_of(text: str):
    """("code" | "theory", key) for a standalone question, or (None, None)."""
    key = detect_coding_topic(text)
    if key and key in SOLUTIONS:
        return "code", key
    key = detect_theory_topic(text)
    if key:
        return "theory", key
    return None, None


def _clean_x(x: str) -> str:
    x = re.sub(r"^(?:the\s+|a\s+|an\s+)", "", x.strip(), flags=re.I)
    return x.strip(" ,?.!")


def is_meta_request(text: str) -> bool:
    """"why?", "explain simpler", "step by step": requests about the previous answer, not a new subject."""
    t = (text or "").strip()
    return is_why_request(t) or is_simpler_request(t) or bool(_META.search(t) and len(t.split()) <= 8)


def is_follow_up(text: str) -> bool:
    """True for messages that only make sense together with the previous topic."""
    t = (text or "").strip()
    if not t:
        return False
    if _LANG_SWITCH.match(t) or is_meta_request(t) or _research_match(t):
        return True
    if any(rx.match(t) for _, rx, _ in _ASPECT_RES) or _DIFFERENCE.match(t) or _ABOUT.match(t) or _WHAT_IF.match(t):
        return True
    if _AND_X.match(t):
        return True
    words = re.findall(r"[a-z0-9']+", t.lower())
    return bool(_PRONOUN.search(t)) and len(words) <= 12


def resolve(text: str, ctx: Optional[Context]) -> Resolution:
    """Rewrite a follow-up into a full question about the active subject."""
    t = (text or "").strip()
    if not ctx or not ctx.subject:
        m = _ABOUT.match(t)
        if m and not is_meta_request(t):  # "what about PACELC?" with no topic yet is just "What is PACELC?"
            x = _clean_x(m.group("x"))
            return Resolution(f"What is {x}?", True, "about", x, x)
        return Resolution(question=t)
    s = ctx.subject

    if is_meta_request(t):
        return Resolution(t, True, "meta", s)
    m = _LANG_SWITCH.match(t)
    if m:
        return Resolution(f"{s} {t}", True, "language", s)

    research = _research_match(t)
    if research:
        a = ctx.anchor or s
        same = a.lower() == s.lower()
        if research == "summary":
            q = f"Summarize the key points of {a}." if same else f"Summarize the key points of {a}, including {s}."
        elif research == "compare_chain":
            q = f"Compare {a} in more detail." if same else f"What is the difference between {a} and {s}?"
        elif research == "relate":
            q = f"How do the parts of {a} relate to each other?" if same else f"How is {s} related to {a}?"
        elif research == "latest":
            q = f"What are the latest developments in {s}?" + ("" if same else f" (in the context of {a})")
        else:
            q = f"What are the key points of {s} and why do they matter?" + ("" if same else f" (in the context of {a})")
        return Resolution(q, True, research, s, "" if same else a)

    m = _DIFFERENCE.match(t)
    if m:
        x = _clean_x(m.group("x"))
        return Resolution(f"What is the difference between {s} and {x}?", True, "difference", s, x)

    for name, rx, tmpl in _ASPECT_RES:
        if rx.match(t):
            if name == "history":  # keep the user's own verb: "who created it?" -> "Who created Python?"
                v = re.search(r"\bwho\s+(invented|discovered|created|developed|proposed|made)\b", t, re.I)
                q = f"Who {v.group(1).lower()} {s}?" if v else f"What is the history of {s}?"
                return Resolution(q, True, name, s)
            return Resolution(tmpl.format(S=s), True, name, s)

    m = _ABOUT.match(t) or _AND_X.match(t)
    if m:
        x = _clean_x(m.group("x"))
        carried = next((tmpl for name, _, tmpl in _ASPECTS if name == ctx.intent), None)
        if ctx.intent in _CARRY_OVER and carried:
            return Resolution(carried.format(S=x), True, ctx.intent, x, x)
        return Resolution(f"What is {x}?", True, "about", x, x)

    if _WHAT_IF.match(t):
        return Resolution(f"In {s}: {t}", True, "what_if", s)

    words = re.findall(r"[a-z0-9']+", t.lower())
    if _PRONOUN.search(t) and len(words) <= 12:
        q = re.sub(r"\bits\b", f"{s}'s", t, flags=re.I)
        q = re.sub(r"\b(?:it|this|that|they|them|these|those)\b(?!\s+(?:is|are)\s+(?:a|an|the)\b)", s, q, count=1, flags=re.I)
        return Resolution(q, True, "pronoun", s)

    return Resolution(question=t)


def build_context(history: Optional[List[dict]]) -> Optional[Context]:
    """Replay the chat (since the last "end chat") to find the active subject and topic."""
    ctx: Optional[Context] = None
    for turn in since_last_reset(history):
        content = (turn.get("content") or "").strip()
        if turn.get("role") == "user":
            if not content or is_terminate(content):
                continue
            if is_meta_request(content) or _LANG_SWITCH.match(content):
                continue  # about the previous answer; the subject stays the same
            res = resolve(content, ctx)
            if ctx is None and res.intent == "about":
                kind, key = _topic_of(res.question)
                ctx = Context(subject=res.subject, kind=kind, key=key, intent="about", anchor=res.subject)
                continue
            if ctx is None and is_follow_up(content):
                continue  # its subject is older than the history window; an answer heading may still give it
            if res.is_follow_up and ctx:
                if res.intent in ("about",) or (res.intent in _CARRY_OVER and res.other):
                    kind, key = _topic_of(res.question)
                    ctx = Context(subject=res.subject, kind=kind, key=key, intent=res.intent, lang=ctx.lang,
                                  anchor=ctx.anchor or ctx.subject)
                else:
                    ctx.intent = res.intent
                continue
            if re.fullmatch(r"(?i)(?:hi|hello|hey|thanks?|thank\s+you|ok(?:ay)?|cool|nice|great)[\s!.]*", content):
                continue  # small talk does not change the topic
            subject = extract_subject(content)
            if not subject:
                continue
            kind, key = _topic_of(content)
            # A new question inside the chain becomes the latest sub-topic; the root question stays
            # the anchor until the user ends the chat.
            ctx = Context(subject=subject, kind=kind, key=key, lang=ctx.lang if ctx else "python",
                          anchor=(ctx.anchor or ctx.subject) if ctx else subject)
        else:
            if ctx is None:
                # The question that started the topic fell out of the history window: recover the
                # topic from a generated answer's heading, such as "### Binary Search: Complexity".
                key = detect_theory_answer(content)
                if key:
                    title = THEORY_TOPICS[key]["title"]
                    ctx = Context(subject=title, kind="theory", key=key, anchor=title)
                else:
                    key = detect_code_answer(content)
                    if key:
                        title = SOLUTIONS[key]["title"]
                        ctx = Context(subject=title, kind="code", key=key, anchor=title)
                if ctx is None:
                    continue
            ctx.last_answer = content
            key = detect_theory_answer(content)
            if key and ctx.kind is None:
                ctx.kind, ctx.key = "theory", key
            key = detect_code_answer(content)
            if key and ctx.kind is None:
                ctx.kind, ctx.key = "code", key
            m = re.search(r"```([a-zA-Z+#]+)\n", content)
            if m:
                ctx.lang = m.group(1).lower()
    return ctx


def resolve_context(prompt: str, history: Optional[List[dict]] = None) -> str:
    """The question to answer for `prompt` in this chat.

    Follow-ups are rewritten against the active chain (its root question and latest sub-topic).
    If the history ends with "end chat" / "drop it" / "bye", the prompt starts a fresh root topic
    and is returned unchanged.
    """
    ctx = build_context(history) if history else None
    res = resolve(prompt, ctx)
    return res.question if res.is_follow_up else (prompt or "").strip()


# ---------------------------------------------------------------- answering from known topics

_SECTION_KEYWORDS = {
    "example": ("example", "in practice", "practice", "the story"),
    "formula": ("formula", "equation", "turns ratio", "critical exponent"),
    "how_works": ("how it works", "working principle", "how to use", "method", "the solution", "proof sketch",
                  "the central result", "the result"),
    "applications": ("uses", "applications", "when to use", "in practice", "what it means", "real uses",
                     "why it matters", "how to choose"),
    "advantages": ("benefits", "advantages", "why it matters", "why the grid", "why iot uses"),
    "limitations": ("does not apply", "limitation", "challenges", "losses", "important distinctions"),
    "disadvantages": ("does not apply", "limitation", "challenges", "losses"),
}


def _sections(markdown: str):
    """[(heading, body)] for each '#### heading' block of a theory answer."""
    parts = re.split(r"^#### +(.+)$", markdown, flags=re.M)
    return [(parts[i].strip(), parts[i + 1].strip()) for i in range(1, len(parts) - 1, 2)]


def _theory_follow_up(res: Resolution, ctx: Context) -> Optional[str]:
    topic = THEORY_TOPICS.get(ctx.key or "")
    if not topic:
        return None
    if res.intent == "summary" and not res.other:  # the chain stayed on this one topic
        return f"### {topic['title']}: Summary\n\n{topic['simple'].strip()}\n"
    if res.intent == "more":
        detailed = f"### {topic['title']}\n**{topic['category']}**\n\n{topic['detailed'].strip()}\n"
        return None if ctx.last_answer.strip() == detailed.strip() else detailed
    keywords = _SECTION_KEYWORDS.get(res.intent or "")
    if not keywords:
        return None
    sections = _sections(topic["detailed"])
    for kw in keywords:  # keyword order is priority order
        found = [(h, b) for h, b in sections if kw in h.lower()]
        if found:
            heading = found[0][0]
            body = "\n\n".join(f"#### {h}\n{b}" for h, b in found) if len(found) > 1 else found[0][1]
            label = re.sub(r"^\d+\.\s*", "", heading) if len(found) == 1 else res.intent.replace("_", " ").title()
            return f"### {topic['title']}: {label}\n\n{body}\n"
    return None


def _code_follow_up(res: Resolution, ctx: Context) -> Optional[str]:
    entry = SOLUTIONS.get(ctx.key or "")
    if not entry:
        return None
    title = entry["title"]
    if res.intent == "complexity":
        why = CODE_WHY.get(ctx.key, "")
        reason = next((ln for ln in why.splitlines() if ln.startswith("- **Complexity**")), "")
        out = f"### {title}: Complexity\n\n- **Time Complexity**: `{entry['time']}`\n- **Space Complexity**: `{entry['space']}`\n"
        return out + (f"\n{reason}\n" if reason else "")
    if res.intent == "example":
        out = f"### {title}: Example\n\n- **Input**: `{entry['in']}`\n- **Output**: `{entry['out']}`\n"
        return out + (f"- **Step by step**: {entry['trace']}\n" if entry.get("trace") else "")
    if res.intent == "how_works":
        return f"### {title}: How It Works\n\n{entry['approach']}\n"
    if res.intent == "more":
        full = synthesize_code_for_topic(ctx.key, ctx.lang)
        return None if not full or ctx.last_answer.strip() == full.strip() else full
    if res.intent == "another_approach":
        backup = BACKUP_SOLUTIONS.get(ctx.key, {})
        codes = backup.get("code", {})
        lang = ctx.lang if ctx.lang in codes else ("python" if "python" in codes else next(iter(codes), None))
        if not lang:
            return None
        note = "" if lang == ctx.lang else f"This approach is shown in {lang.capitalize()}; it is not available in {ctx.lang.capitalize()} yet.\n\n"
        return (f"### {title}: Another Approach\n\n{note}{backup.get('approach', '')}\n\n"
                f"- **Time Complexity**: `{backup.get('time', entry['time'])}`\n"
                f"- **Space Complexity**: `{backup.get('space', entry['space'])}`\n\n"
                f"```{lang}\n{codes[lang].strip()}\n```\n")
    return None


NO_TOPIC_ANSWER = "Which topic do you mean? This chat has no topic yet, so please include it in your question."


def needs_topic(text: str, ctx: Optional[Context]) -> bool:
    """A follow-up ("its advantages?", "how does it work?") asked when the chat has no topic yet."""
    t = (text or "").strip()
    if ctx is not None or not t or is_meta_request(t) or _LANG_SWITCH.match(t):
        return False
    # Only messages that cannot mean anything on their own: an aspect that points back with a
    # pronoun ("what are its advantages?") or a bare fragment ("advantages", "tell me more").
    # "what is time complexity" is a real question and is answered normally.
    if _research_match(t):
        return True  # "summarize", "compare them", "how are they related?" need a chain to work on
    aspect = any(rx.match(t) for _, rx, _ in _ASPECT_RES) or bool(_DIFFERENCE.match(t))
    return aspect and (bool(_PRONOUN.search(t)) or len(re.findall(r"[a-z0-9']+", t.lower())) <= 3)


def answer_follow_up(res: Resolution, ctx: Optional[Context]) -> Optional[str]:
    """A direct answer for a follow-up about a known theory or code topic, or None."""
    if not ctx or not res.is_follow_up or not ctx.key:
        return None
    if ctx.kind == "theory":
        return _theory_follow_up(res, ctx)
    if ctx.kind == "code":
        return _code_follow_up(res, ctx)
    return None


def curated_answer_fits(res: Resolution, matched_question: str, answer: str = "") -> bool:
    """A curated answer only counts for an aspect follow-up if it is about that aspect."""
    words = ASPECT_WORDS.get(res.intent or "")
    if not res.is_follow_up or not words:
        return True
    q = (matched_question or "").lower()
    if any(w in q for w in words):
        return True
    # "Who created Linux?" is answered by "What is Linux?" when that answer names the creator.
    return res.intent == "history" and bool(
        re.search(r"\b(?:created|invented|founded|developed|discovered|proposed|designed)\s+by\b", answer or "", re.I))
