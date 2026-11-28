# Tiny Brain Tokenizer Engine
# Converts arbitrary text into integer token tensors and decodes back to text.

import json
import os
import unicodedata
from typing import Dict, List, Optional

# Common typographic characters mapped to the plain-ASCII characters the model knows.
_ASCII_REPLACEMENTS = {
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u2032": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u2033": '"',
    "\u2013": "-", "\u2014": "-", "\u2212": "-", "\u2026": "...",
    "\u00a0": " ", "\t": " ", "\r": "",
    "\u00d7": "x", "\u00f7": "/",
}


def normalize_text(text: str) -> str:
    """Map typographic punctuation and accented letters to plain ASCII (e.g. 'caf\u00e9' -> 'cafe')."""
    for src, dst in _ASCII_REPLACEMENTS.items():
        text = text.replace(src, dst)
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


class Tokenizer:
    """
    Character-level tokenizer with <UNK> fallback, special tokens (<PAD>, <UNK>, <BOS>, <EOS>),
    and JSON serialization. The default vocabulary covers all printable ASCII characters plus
    newline, so editing the training data never changes the vocabulary.
    """
    PAD_TOKEN = "<PAD>"
    UNK_TOKEN = "<UNK>"
    BOS_TOKEN = "<BOS>"
    EOS_TOKEN = "<EOS>"
    SPECIAL_TOKENS = [PAD_TOKEN, UNK_TOKEN, BOS_TOKEN, EOS_TOKEN]

    def __init__(self, vocab_path: Optional[str] = None):
        self.char_to_id: Dict[str, int] = {}
        self.id_to_char: Dict[int, str] = {}
        self.vocab_size: int = 0

        if vocab_path and os.path.exists(vocab_path):
            self.load(vocab_path)

    # ---------- building ----------
    def _build(self, chars) -> None:
        all_tokens = self.SPECIAL_TOKENS + [c for c in chars if c not in self.SPECIAL_TOKENS]
        self.char_to_id = {ch: i for i, ch in enumerate(all_tokens)}
        self.id_to_char = {i: ch for i, ch in enumerate(all_tokens)}
        self.vocab_size = len(all_tokens)

    def fit_printable(self) -> None:
        """Fixed vocabulary: newline + printable ASCII (space through '~')."""
        self._build(["\n"] + [chr(c) for c in range(32, 127)])

    def fit_on_text(self, text: str) -> None:
        """Vocabulary from the unique characters in `text` (kept for experiments)."""
        self._build(sorted(set(text)))

    @classmethod
    def from_dict(cls, char_to_id: Dict[str, int]) -> "Tokenizer":
        tok = cls()
        tok.char_to_id = dict(char_to_id)
        tok.id_to_char = {i: ch for ch, i in char_to_id.items()}
        tok.vocab_size = len(char_to_id)
        return tok

    # ---------- encode / decode ----------
    def encode(self, text: str, add_special: bool = False, normalize: bool = True) -> List[int]:
        """Convert a string into token IDs. Unknown characters become <UNK>."""
        if not self.char_to_id:
            raise ValueError("Tokenizer has not been fitted or loaded with a vocabulary.")
        if normalize:
            text = normalize_text(text)

        unk_id = self.char_to_id[self.UNK_TOKEN]
        tokens = [self.char_to_id.get(ch, unk_id) for ch in text]

        if add_special:
            return [self.bos_id] + tokens + [self.eos_id]
        return tokens

    def decode(self, token_ids: List[int], skip_special: bool = True) -> str:
        """Convert token IDs back into text. Unknown IDs are dropped."""
        special = set(self.SPECIAL_TOKENS)
        chars = []
        for tid in token_ids:
            char = self.id_to_char.get(tid, "")
            if skip_special and char in special:
                continue
            chars.append(char)
        return "".join(chars)

    # ---------- persistence ----------
    def save(self, filepath: str) -> None:
        data = {
            "char_to_id": self.char_to_id,
            "id_to_char": {str(k): v for k, v in self.id_to_char.items()},
            "vocab_size": self.vocab_size,
        }
        directory = os.path.dirname(filepath)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, filepath: str) -> None:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.char_to_id = data["char_to_id"]
        self.id_to_char = {int(k): v for k, v in data["id_to_char"].items()}
        self.vocab_size = data["vocab_size"]

    @property
    def pad_id(self) -> int:
        return self.char_to_id[self.PAD_TOKEN]

    @property
    def unk_id(self) -> int:
        return self.char_to_id[self.UNK_TOKEN]

    @property
    def bos_id(self) -> int:
        return self.char_to_id[self.BOS_TOKEN]

    @property
    def eos_id(self) -> int:
        return self.char_to_id[self.EOS_TOKEN]
