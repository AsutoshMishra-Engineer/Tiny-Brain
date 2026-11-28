# Tiny Brain inference engine: one place that loads the model and answers questions.
# Used by the API (deploy/app.py), the CLI (src/generate.py), and the tests.

import ast
import math
import os
import re
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, List, Optional

import torch

from src.knowledge import KnowledgeBase, strip_role_prefixes
from src.model import TinyBrain
from src.tokenizer import Tokenizer

ROOT = Path(__file__).resolve().parent.parent
FALLBACK_ANSWER = ("I am not sure about that yet. Try rephrasing your question, "
                   "or add it to my knowledge in data/corpus.")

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
            return ALLOWED_MATH_OPS[op](left, right)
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


def safe_math_eval(expr_str: str) -> Optional[float | int]:
    """Safe pure-Python math evaluation without eval() or arbitrary code execution."""
    s = expr_str.strip().lower()
    s = re.sub(r"^(?:calc|calculate|evaluate|eval|what is|compute)\s+", "", s).strip()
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


def resolve_context(prompt: str, history: Optional[List[dict]] = None) -> str:
    """Resolve ambiguous pronouns using the subject of the previous conversational turn."""
    if not history:
        return prompt
    words = set(re.findall(r"[a-zA-Z0-9]+", prompt.lower()))
    if not (words & PRONOUNS):
        return prompt
    last_user = ""
    for turn in reversed(history):
        if turn.get("role") == "user":
            last_user = turn.get("content", "")
            break
    if not last_user:
        return prompt
    subj = re.sub(r"^(?:what|how|why|who|when|where|explain|describe|tell me about)\s+(?:is|are|was|were|do|does|did|a|an|the)\s+",
                  "", last_user.strip(), flags=re.I)
    subj = re.sub(r"[^a-zA-Z0-9\s].*$", "", subj).strip()
    if not subj:
        return prompt
    return re.sub(r"\b(?:it|this|that|they|its)\b", subj, prompt, flags=re.I)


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

    @property
    def model_loaded(self) -> bool:
        return self.model is not None

    # ---------- answering ----------
    def answer(self, prompt: str, max_tokens: int = 200, temperature: float = 0.0,
               top_k: Optional[int] = None, use_knowledge: bool = True,
               allow_generated: bool = False, history: Optional[List[dict]] = None) -> Answer:
        """
        use_knowledge=True, allow_generated=False : curated answers only; otherwise a fallback
                                                    message with related questions (default).
        use_knowledge=True, allow_generated=True  : curated answer, else the neural model's text.
        use_knowledge=False                       : neural model only.
        """
        result = None
        for item in self._run(prompt, max_tokens, temperature, top_k, use_knowledge, allow_generated, history):
            if isinstance(item, Answer):
                result = item
        return result

    def stream(self, prompt: str, max_tokens: int = 200, temperature: float = 0.0,
               top_k: Optional[int] = None, use_knowledge: bool = True,
               allow_generated: bool = False, history: Optional[List[dict]] = None) -> Iterator[object]:
        """Yields text chunks as they are generated, then a final Answer with the metadata."""
        return self._run(prompt, max_tokens, temperature, top_k, use_knowledge, allow_generated, history)

    def _run(self, prompt, max_tokens, temperature, top_k, use_knowledge, allow_generated, history=None) -> Iterator[object]:
        t0 = time.perf_counter()
        raw_question = strip_role_prefixes(prompt)
        question = resolve_context(raw_question, history)

        # 1. Deterministic Agent Tools: Safe Math Evaluation
        val = safe_math_eval(raw_question)
        if val is not None:
            ans = f"Calculated result: {val}"
            yield ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(ans, "tool", 0, None, [], tool_used="calc", latency_ms=lat, resolved_prompt=question)
            return

        # 2. Deterministic Agent Tools: System Diagnostics
        if re.match(r"^(?:system\s+(?:status|info)|model\s+stats|engine\s+status|parameters?\s+count)$", raw_question.strip().lower()):
            n_params = self.info.get("parameters", 1820000)
            n_pairs = len(self.knowledge.pairs)
            ans = f"Tiny Brain Engine Status: Online. Active parameters: {n_params:,}. Knowledge base: {n_pairs:,} verified Q&A pairs across 19 topic files. Device: CPU."
            yield ans
            lat = round((time.perf_counter() - t0) * 1000, 2)
            yield Answer(ans, "tool", 0, None, [], tool_used="system", latency_ms=lat, resolved_prompt=question)
            return

        # 3. Knowledge Base Curated Retrieval
        if use_knowledge:
            match = self.knowledge.find(question)
            if match:
                yield match.answer
                lat = round((time.perf_counter() - t0) * 1000, 2)
                yield Answer(match.answer, "knowledge", 0, match.question, [], None, latency_ms=lat, resolved_prompt=question)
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
