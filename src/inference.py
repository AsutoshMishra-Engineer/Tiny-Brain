# Tiny Brain inference engine: one place that loads the model and answers questions.
# Used by the API (deploy/app.py), the CLI (src/generate.py), and the tests.

import os
import threading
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


def _path_from_env(var: str, default: Path) -> Path:
    value = os.getenv(var)
    if not value:
        return default
    p = Path(value)
    return p if p.is_absolute() else ROOT / p


@dataclass
class Answer:
    completion: str
    source: str                      # "knowledge", "model", or "fallback"
    tokens_generated: int = 0
    matched_question: Optional[str] = None
    suggestions: List[str] = field(default_factory=list)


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
               allow_generated: bool = False) -> Answer:
        """
        use_knowledge=True, allow_generated=False : curated answers only; otherwise a fallback
                                                    message with related questions (default).
        use_knowledge=True, allow_generated=True  : curated answer, else the neural model's text.
        use_knowledge=False                       : neural model only.
        """
        result = None
        for item in self._run(prompt, max_tokens, temperature, top_k, use_knowledge, allow_generated):
            if isinstance(item, Answer):
                result = item
        return result

    def stream(self, prompt: str, max_tokens: int = 200, temperature: float = 0.0,
               top_k: Optional[int] = None, use_knowledge: bool = True,
               allow_generated: bool = False) -> Iterator[object]:
        """Yields text chunks as they are generated, then a final Answer with the metadata."""
        return self._run(prompt, max_tokens, temperature, top_k, use_knowledge, allow_generated)

    def _run(self, prompt, max_tokens, temperature, top_k, use_knowledge, allow_generated) -> Iterator[object]:
        question = strip_role_prefixes(prompt)

        if use_knowledge:
            match = self.knowledge.find(question)
            if match:
                yield match.answer
                yield Answer(match.answer, "knowledge", 0, match.question)
                return

        suggestions = self.knowledge.suggest(question) if use_knowledge else []
        # The small model's free-form text is usually unreliable, so it is only returned when the
        # caller asks for it (allow_generated) or bypasses the knowledge base entirely.
        if not self.model_loaded or (use_knowledge and not allow_generated):
            yield FALLBACK_ANSWER
            yield Answer(FALLBACK_ANSWER, "fallback", 0, None, suggestions)
            return

        text, n_tokens = "", 0
        with self._lock:
            for chunk, n_tokens in self._generate(question, max_tokens, temperature, top_k):
                text += chunk
                yield chunk
        completion = self._clean(text)
        if not completion:
            yield Answer(FALLBACK_ANSWER, "fallback", n_tokens, None, suggestions)
            return
        yield Answer(completion, "model", n_tokens, None, suggestions)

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
