# Tiny Brain: Pure PyTorch Transformer Decoder (GPT Architecture)
# Zero third-party API dependencies. Every matrix multiplication and attention head is here.

from typing import Iterator, Optional, Sequence, Tuple
import torch
import torch.nn as nn
import torch.nn.functional as F

class CausalSelfAttention(nn.Module):
    """
    Multi-Head Causal (Autoregressive) Self-Attention.
    Computes Q, K, V projections, applies triangular look-ahead mask, and projects back.
    """
    def __init__(self, d_model: int = 384, n_head: int = 6, block_size: int = 256, dropout: float = 0.1):
        super().__init__()
        assert d_model % n_head == 0, f"d_model ({d_model}) must be divisible by n_head ({n_head})"
        
        self.d_model = d_model
        self.n_head = n_head
        self.head_dim = d_model // n_head
        self.block_size = block_size
        
        # Batch matrix projection for Q, K, V in one single linear layer
        self.qkv_projection = nn.Linear(d_model, 3 * d_model, bias=False)
        # Output projection
        self.out_projection = nn.Linear(d_model, d_model, bias=False)
        
        self.attn_dropout_p = dropout
        self.resid_dropout = nn.Dropout(dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        B, T, C = x.shape  # Batch, Sequence Length (Time), Embedding Dim
        
        # 1. Project inputs into Query, Key, and Value
        qkv = self.qkv_projection(x)  # [B, T, 3 * C]
        q, k, v = qkv.chunk(3, dim=-1)  # Each is [B, T, C]
        
        # 2. Reshape into [B, n_head, T, head_dim] for parallel attention computation
        q = q.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        k = k.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        v = v.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        
        # 3-6. Softmax(Q K^T / sqrt(head_dim) + causal mask) V
        # PyTorch's fused kernel computes exactly this, with the lower-triangular mask
        # applied by is_causal=True, using less memory and time than explicit matmuls.
        out = F.scaled_dot_product_attention(
            q, k, v,
            dropout_p=self.attn_dropout_p if self.training else 0.0,
            is_causal=True,
        )  # [B, n_head, T, head_dim]
        
        # 7. Concatenate all heads and project back to d_model
        out = out.transpose(1, 2).contiguous().view(B, T, C)
        out = self.resid_dropout(self.out_projection(out))
        return out

class FeedForward(nn.Module):
    """
    Position-wise Feed-Forward Network:
    Linear(d_model -> 4*d_model) -> GELU -> Linear(4*d_model -> d_model) -> Dropout
    """
    def __init__(self, d_model: int = 384, mult: int = 4, dropout: float = 0.1):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d_model, mult * d_model),
            nn.GELU(),
            nn.Linear(mult * d_model, d_model),
            nn.Dropout(dropout)
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)

class TransformerBlock(nn.Module):
    """
    Pre-LayerNorm Transformer Decoder Block with Residual Highway.
    x = x + Attn(LayerNorm(x))
    x = x + FFN(LayerNorm(x))
    """
    def __init__(self, d_model: int = 384, n_head: int = 6, block_size: int = 256, dropout: float = 0.1):
        super().__init__()
        self.ln1 = nn.LayerNorm(d_model)
        self.attn = CausalSelfAttention(d_model=d_model, n_head=n_head, block_size=block_size, dropout=dropout)
        self.ln2 = nn.LayerNorm(d_model)
        self.ffn = FeedForward(d_model=d_model, mult=4, dropout=dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # Pre-LN with residual connection
        x = x + self.attn(self.ln1(x))
        x = x + self.ffn(self.ln2(x))
        return x

class TinyBrain(nn.Module):
    """
    Tiny Brain: Autonomous Decoder-Only Language Model.
    Consists of Token Embeddings, Positional Embeddings, stacked Transformer Blocks,
    and a Linear LM Head with weight tying.
    """
    def __init__(
        self,
        vocab_size: int,
        block_size: int = 256,
        d_model: int = 384,
        n_head: int = 6,
        n_layer: int = 6,
        dropout: float = 0.1
    ):
        super().__init__()
        self.vocab_size = vocab_size
        self.block_size = block_size
        self.d_model = d_model
        
        # Embedding tables
        self.token_embeddings = nn.Embedding(vocab_size, d_model)
        self.position_embeddings = nn.Embedding(block_size, d_model)
        self.drop = nn.Dropout(dropout)
        
        # Stacked Transformer Decoder Blocks
        self.blocks = nn.ModuleList([
            TransformerBlock(d_model=d_model, n_head=n_head, block_size=block_size, dropout=dropout)
            for _ in range(n_layer)
        ])
        
        # Final Layer Normalization
        self.ln_f = nn.LayerNorm(d_model)
        
        # Output Linear Head (Projects d_model -> vocab_size)
        self.lm_head = nn.Linear(d_model, vocab_size, bias=False)
        
        # Weight tying: share parameters between token embedding & output projection
        self.lm_head.weight = self.token_embeddings.weight
        
        # Initialize weights with standard Gaussian scaled by depth
        self.apply(self._init_weights)

    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                torch.nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
        elif isinstance(module, nn.LayerNorm):
            torch.nn.init.zeros_(module.bias)
            torch.nn.init.ones_(module.weight)

    def forward(
        self,
        idx: torch.Tensor,
        targets: Optional[torch.Tensor] = None
    ) -> Tuple[torch.Tensor, Optional[torch.Tensor]]:
        """
        Forward pass.
        Args:
            idx: Tensor of shape [Batch, Sequence_Length]
            targets: Optional ground-truth token tensor [Batch, Sequence_Length]
        Returns:
            logits: [Batch, Sequence_Length, Vocab_Size]
            loss: Cross-entropy scalar loss (if targets provided)
        """
        device = idx.device
        B, T = idx.shape
        if T == 0:
            raise ValueError("Input sequence is empty; provide at least one token.")
        
        # Guard: truncate input sequence if longer than context window
        if T > self.block_size:
            idx = idx[:, -self.block_size:]
            T = self.block_size
            if targets is not None:
                targets = targets[:, -self.block_size:]
        
        # Position indices: [0, 1, 2, ..., T-1]
        pos = torch.arange(0, T, dtype=torch.long, device=device)
        
        # Sum token embeddings and positional embeddings
        tok_emb = self.token_embeddings(idx)  # [B, T, d_model]
        pos_emb = self.position_embeddings(pos)  # [T, d_model]
        x = self.drop(tok_emb + pos_emb)
        
        # Pass sequentially through Transformer Blocks
        for block in self.blocks:
            x = block(x)
            
        # Apply final LayerNorm
        x = self.ln_f(x)
        
        # Project to vocabulary logits
        logits = self.lm_head(x)  # [B, T, vocab_size]
        
        # Calculate loss if targets are provided
        loss = None
        if targets is not None:
            # Flatten B and T to compute CrossEntropyLoss over all sequence positions
            loss = F.cross_entropy(logits.view(-1, self.vocab_size), targets.view(-1))
            
        return logits, loss

    @torch.no_grad()
    def generate(
        self,
        idx: torch.Tensor,
        max_new_tokens: int = 150,
        temperature: float = 0.8,
        top_k: Optional[int] = 40,
        stop_ids: Sequence[int] = (),
    ) -> torch.Tensor:
        """
        Autoregressive generation with temperature and top-k sampling.
        Returns the prompt plus generated tokens. Stops early when a token in `stop_ids`
        is produced (the stop token is included in the output).
        """
        new_tokens = list(self.iter_generate(idx, max_new_tokens, temperature, top_k, stop_ids))
        if not new_tokens:
            return idx
        return torch.cat((idx, torch.tensor([new_tokens], dtype=idx.dtype, device=idx.device)), dim=1)

    @torch.no_grad()
    def iter_generate(
        self,
        idx: torch.Tensor,
        max_new_tokens: int = 150,
        temperature: float = 0.8,
        top_k: Optional[int] = 40,
        stop_ids: Sequence[int] = (),
    ) -> Iterator[int]:
        """Yield generated token IDs one at a time (batch size 1). Used for streaming."""
        if idx.dim() != 2 or idx.size(0) != 1:
            raise ValueError("iter_generate expects a tensor of shape [1, T].")
        if idx.size(1) == 0:
            raise ValueError("Prompt is empty; provide at least one token.")
        self.eval()
        stop = set(stop_ids)
        for _ in range(max_new_tokens):
            # Crop context window to block_size if sequence has grown too long
            idx_cond = idx if idx.size(1) <= self.block_size else idx[:, -self.block_size:]
            
            # Forward pass to get logits for the current sequence
            logits, _ = self(idx_cond)
            
            # Focus only on the logits of the very last token in the sequence
            logits = logits[:, -1, :]  # [B, vocab_size]
            
            # Temperature scaling
            if temperature <= 0.0:
                # Greedy argmax
                next_token = torch.argmax(logits, dim=-1, keepdim=True)
            else:
                logits = logits / temperature
                
                # Optional Top-K filtering
                if top_k is not None and top_k > 0:
                    v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                    logits[logits < v[:, [-1]]] = float("-inf")
                    
                # Apply softmax to convert logits to probabilities
                probs = F.softmax(logits, dim=-1)
                # Sample the next token from the distribution
                next_token = torch.multinomial(probs, num_samples=1)
                
            # Append sampled token to running sequence
            idx = torch.cat((idx, next_token), dim=1)
            token = int(next_token.item())
            yield token
            if token in stop:
                return

    def get_num_params(self) -> int:
        """Returns total number of trainable parameters in the model."""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)

    @classmethod
    def from_checkpoint(cls, checkpoint: dict) -> "TinyBrain":
        """Build a model from a checkpoint dict saved by src/train.py (dropout off)."""
        config = checkpoint["config"]
        model = cls(
            vocab_size=config["vocab_size"],
            block_size=config["block_size"],
            d_model=config["d_model"],
            n_head=config["n_head"],
            n_layer=config["n_layer"],
            dropout=0.0,
        )
        # Older checkpoints stored an explicit causal-mask buffer that is no longer needed.
        state = {k: v for k, v in checkpoint["model_state_dict"].items() if not k.endswith("causal_mask")}
        model.load_state_dict(state)
        model.eval()
        return model
