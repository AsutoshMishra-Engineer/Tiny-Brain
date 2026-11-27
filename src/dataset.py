# Tiny Brain Dataset & Batching Pipeline
# Creates sliding window training pairs (x_t, y_{t+1}) for next-token prediction.

import os
from typing import Tuple
import torch
from torch.utils.data import Dataset, DataLoader
from src.tokenizer import Tokenizer

class TextDataset(Dataset):
    """
    Slices a continuous stream of token IDs into context blocks of length `block_size`.
    Supports a configurable `stride` to balance training coverage with epoch speed.
    """
    def __init__(self, token_ids: list, block_size: int = 128, stride: int = 4):
        self.block_size = block_size
        self.stride = stride
        self.data = torch.tensor(token_ids, dtype=torch.long)
        
        if len(self.data) <= self.block_size:
            raise ValueError(
                f"Dataset length ({len(self.data)}) must be strictly greater than block_size ({self.block_size})."
            )
        
        # Precompute valid start indices
        self.indices = list(range(0, len(self.data) - self.block_size, self.stride))

    def __len__(self) -> int:
        return len(self.indices)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        start = self.indices[idx]
        chunk = self.data[start : start + self.block_size + 1]
        x = chunk[:-1]
        y = chunk[1:]
        return x, y

def create_dataloaders(
    text_path: str,
    tokenizer: Tokenizer,
    block_size: int = 128,
    batch_size: int = 16,
    stride: int = 4,
    train_split: float = 0.9,
    num_workers: int = 0
) -> Tuple[DataLoader, DataLoader]:
    """Loads raw text, encodes it with the tokenizer, and returns train & val DataLoaders."""
    with open(text_path, "r", encoding="utf-8") as f:
        raw_text = f.read()

    token_ids = tokenizer.encode(raw_text)
    split_idx = int(len(token_ids) * train_split)
    
    train_tokens = token_ids[:split_idx]
    val_tokens = token_ids[split_idx:]
    
    train_dataset = TextDataset(train_tokens, block_size=block_size, stride=stride)
    val_dataset = TextDataset(val_tokens, block_size=block_size, stride=stride)
    
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        drop_last=True,
        num_workers=num_workers
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        drop_last=False,
        num_workers=num_workers
    )
    
    return train_loader, val_loader
