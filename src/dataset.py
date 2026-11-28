# Tiny Brain Dataset & Batching Pipeline
# Loads the training corpus and creates (x_t, y_{t+1}) pairs for next-token prediction.

from pathlib import Path
from typing import Dict, Optional, Tuple

import torch
from torch.utils.data import Dataset

from src.knowledge import PLACEHOLDER_RE, load_corpus_files
from src.tokenizer import normalize_text


def load_training_text(corpus_path, facts: Optional[Dict[str, object]] = None) -> str:
    """
    Read every .txt file in `corpus_path` (or a single file), drop '#' comment lines,
    fill {placeholders} with real model facts, and join the files with blank lines.
    """
    facts = facts or {}
    files = load_corpus_files(Path(corpus_path))
    if not files:
        raise FileNotFoundError(f"No .txt files found in {corpus_path}")
    parts = []
    for _, text in files:
        lines = [ln.rstrip() for ln in text.splitlines() if not ln.lstrip().startswith("#")]
        parts.append("\n".join(lines).strip())
    text = "\n\n".join(parts) + "\n"
    text = PLACEHOLDER_RE.sub(lambda m: str(facts.get(m.group(1), m.group(0))), text)
    return normalize_text(text)


def split_train_val(token_ids: torch.Tensor, val_fraction: float = 0.1, chunk: int = 2000) -> Tuple[torch.Tensor, torch.Tensor]:
    """
    Interleaved split: every k-th chunk of `chunk` tokens goes to validation, so validation
    covers all topics instead of only the last file.
    """
    if not 0 < val_fraction < 1:
        raise ValueError("val_fraction must be between 0 and 1")
    every = max(2, round(1 / val_fraction))
    train_parts, val_parts = [], []
    for n, start in enumerate(range(0, len(token_ids), chunk)):
        (val_parts if n % every == every - 1 else train_parts).append(token_ids[start:start + chunk])
    if not val_parts:  # corpus shorter than `every` chunks: hold out the tail instead
        cut = int(len(token_ids) * (1 - val_fraction))
        return token_ids[:cut], token_ids[cut:]
    return torch.cat(train_parts), torch.cat(val_parts)


def get_batch(data: torch.Tensor, batch_size: int, block_size: int, generator: Optional[torch.Generator] = None):
    """Sample `batch_size` random windows of length block_size (+1 for targets)."""
    if len(data) <= block_size:
        raise ValueError(f"Data length ({len(data)}) must be greater than block_size ({block_size}).")
    starts = torch.randint(0, len(data) - block_size, (batch_size,), generator=generator)
    x = torch.stack([data[s:s + block_size] for s in starts])
    y = torch.stack([data[s + 1:s + block_size + 1] for s in starts])
    return x, y


class TextDataset(Dataset):
    """
    Slices a continuous stream of token IDs into context blocks of length `block_size`,
    with a configurable `stride`. Kept for experiments; src/train.py uses get_batch().
    """
    def __init__(self, token_ids: list, block_size: int = 128, stride: int = 4):
        self.block_size = block_size
        self.stride = stride
        self.data = torch.tensor(token_ids, dtype=torch.long)

        if len(self.data) <= self.block_size:
            raise ValueError(
                f"Dataset length ({len(self.data)}) must be strictly greater than block_size ({self.block_size})."
            )
        self.indices = list(range(0, len(self.data) - self.block_size, self.stride))

    def __len__(self) -> int:
        return len(self.indices)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        start = self.indices[idx]
        chunk = self.data[start : start + self.block_size + 1]
        return chunk[:-1], chunk[1:]
