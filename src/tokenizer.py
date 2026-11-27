# Tiny Brain Tokenizer Engine
# Converts arbitrary text into integer token tensors and decodes back to text.

import json
import os
from typing import List, Dict

class Tokenizer:
    """
    A robust character-level tokenizer with out-of-vocabulary (<UNK>) protection,
    special boundary tokens (<PAD>, <BOS>, <EOS>), and JSON serialization.
    """
    PAD_TOKEN = "<PAD>"
    UNK_TOKEN = "<UNK>"
    BOS_TOKEN = "<BOS>"
    EOS_TOKEN = "<EOS>"

    def __init__(self, vocab_path: str = None):
        self.char_to_id: Dict[str, int] = {}
        self.id_to_char: Dict[int, str] = {}
        self.vocab_size: int = 0
        
        if vocab_path and os.path.exists(vocab_path):
            self.load(vocab_path)

    def fit_on_text(self, text: str) -> None:
        """Extract unique characters from text and build index mapping."""
        unique_chars = sorted(list(set(text)))
        special_tokens = [self.PAD_TOKEN, self.UNK_TOKEN, self.BOS_TOKEN, self.EOS_TOKEN]
        
        all_tokens = special_tokens + [c for c in unique_chars if c not in special_tokens]
        self.char_to_id = {ch: i for i, ch in enumerate(all_tokens)}
        self.id_to_char = {i: ch for i, ch in enumerate(all_tokens)}
        self.vocab_size = len(all_tokens)

    def encode(self, text: str, add_special: bool = False) -> List[int]:
        """Convert a string into a list of integer token IDs with OOV fallback."""
        if not self.char_to_id:
            raise ValueError("Tokenizer has not been fitted or loaded with a vocabulary.")
        
        unk_id = self.char_to_id[self.UNK_TOKEN]
        tokens = [self.char_to_id.get(ch, unk_id) for ch in text]
        
        if add_special:
            bos_id = self.char_to_id[self.BOS_TOKEN]
            eos_id = self.char_to_id[self.EOS_TOKEN]
            return [bos_id] + tokens + [eos_id]
        
        return tokens

    def decode(self, token_ids: List[int], skip_special: bool = True) -> str:
        """Convert a list of integer token IDs back into human-readable text."""
        chars = []
        special = {self.PAD_TOKEN, self.UNK_TOKEN, self.BOS_TOKEN, self.EOS_TOKEN}
        
        for tid in token_ids:
            char = self.id_to_char.get(tid, "")
            if skip_special and char in special:
                continue
            chars.append(char)
        return "".join(chars)

    def save(self, filepath: str) -> None:
        """Serialize vocabulary mappings to JSON."""
        data = {
            "char_to_id": self.char_to_id,
            "id_to_char": {str(k): v for k, v in self.id_to_char.items()},
            "vocab_size": self.vocab_size
        }
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, filepath: str) -> None:
        """Load vocabulary mappings from JSON."""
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
