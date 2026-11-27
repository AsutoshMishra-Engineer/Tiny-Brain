# Tiny Brain Training Engine
# Trains the Transformer from scratch using PyTorch and AdamW optimizer.

import argparse
import json
import math
import os
import time
import torch
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR

from src.tokenizer import Tokenizer
from src.dataset import create_dataloaders
from src.model import TinyBrain

def get_args():
    parser = argparse.ArgumentParser(description="Train Tiny Brain Language Model")
    parser.add_argument("--data_path", type=str, default="data/raw_dataset.txt", help="Path to raw training text")
    parser.add_argument("--vocab_path", type=str, default="data/vocab.json", help="Path to save/load tokenizer vocab")
    parser.add_argument("--checkpoint_dir", type=str, default="checkpoints", help="Directory to save weights")
    parser.add_argument("--epochs", type=int, default=15, help="Number of training epochs")
    parser.add_argument("--batch_size", type=int, default=16, help="Training batch size")
    parser.add_argument("--block_size", type=int, default=128, help="Context window length (tokens)")
    parser.add_argument("--d_model", type=int, default=128, help="Embedding dimension")
    parser.add_argument("--n_head", type=int, default=4, help="Number of attention heads")
    parser.add_argument("--n_layer", type=int, default=4, help="Number of transformer layers")
    parser.add_argument("--lr", type=float, default=1e-3, help="Learning rate")
    parser.add_argument("--weight_decay", type=float, default=1e-2, help="AdamW weight decay")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    return parser.parse_args()

def train():
    args = get_args()
    torch.manual_seed(args.seed)
    device = torch.device("cpu")
    
    # 1. Limit CPU threads to avoid freezing other applications
    torch.set_num_threads(min(8, os.cpu_count() or 4))
    
    print("=" * 60)
    print("🧠 TINY BRAIN: PRE-TRAINING ENGINE INITIALIZED")
    print("=" * 60)
    print(f"Device: {device} (Intel MKL/AVX2 accelerated)")
    print(f"Dataset: {args.data_path}")
    print(f"Batch Size: {args.batch_size} | Block Size: {args.block_size} | Epochs: {args.epochs}")
    
    # 2. Build or load vocabulary & Tokenizer
    tokenizer = Tokenizer()
    with open(args.data_path, "r", encoding="utf-8") as f:
        raw_text = f.read()
        
    tokenizer.fit_on_text(raw_text)
    tokenizer.save(args.vocab_path)
    print(f"✓ Tokenizer built: Vocabulary Size = {tokenizer.vocab_size} unique tokens")
    
    # 3. Create DataLoaders
    train_loader, val_loader = create_dataloaders(
        text_path=args.data_path,
        tokenizer=tokenizer,
        block_size=args.block_size,
        batch_size=args.batch_size,
        train_split=0.9
    )
    print(f"✓ DataLoaders ready: {len(train_loader)} train batches, {len(val_loader)} val batches per epoch")
    
    # 4. Initialize Tiny Brain Architecture
    model = TinyBrain(
        vocab_size=tokenizer.vocab_size,
        block_size=args.block_size,
        d_model=args.d_model,
        n_head=args.n_head,
        n_layer=args.n_layer,
        dropout=0.1
    ).to(device)
    
    total_params = model.get_num_params()
    param_mb = (total_params * 4) / (1024 * 1024)
    print(f"✓ Tiny Brain instantiated: {total_params:,} parameters (~{param_mb:.2f} MB in RAM)")
    
    # 5. Optimizer & Scheduler
    optimizer = AdamW(model.parameters(), lr=args.lr, weight_decay=args.weight_decay, betas=(0.9, 0.95))
    scheduler = CosineAnnealingLR(optimizer, T_max=args.epochs * len(train_loader), eta_min=1e-5)
    
    os.makedirs(args.checkpoint_dir, exist_ok=True)
    best_val_loss = float("inf")
    start_time = time.time()
    
    # 6. Training Loop
    print("\nStarting optimization...")
    for epoch in range(1, args.epochs + 1):
        model.train()
        total_train_loss = 0.0
        
        for step, (x, y) in enumerate(train_loader):
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad(set_to_none=True)
            
            # Forward pass
            _, loss = model(x, targets=y)
            
            # Backward pass & Gradient clipping (prevents exploding gradients)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            
            # Weight update
            optimizer.step()
            scheduler.step()
            total_train_loss += loss.item()
            
        avg_train_loss = total_train_loss / len(train_loader)
        
        # Validation evaluation
        model.eval()
        total_val_loss = 0.0
        with torch.no_grad():
            for x_val, y_val in val_loader:
                x_val, y_val = x_val.to(device), y_val.to(device)
                _, val_loss = model(x_val, targets=y_val)
                total_val_loss += val_loss.item()
                
        avg_val_loss = total_val_loss / max(1, len(val_loader))
        
        # Checkpoint saving
        checkpoint_data = {
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "train_loss": avg_train_loss,
            "val_loss": avg_val_loss,
            "config": {
                "vocab_size": tokenizer.vocab_size,
                "block_size": args.block_size,
                "d_model": args.d_model,
                "n_head": args.n_head,
                "n_layer": args.n_layer
            }
        }
        # Always save latest
        torch.save(checkpoint_data, os.path.join(args.checkpoint_dir, "latest_model.pt"))
        
        # Save best if lower val loss or if loss is well converged
        if avg_val_loss < best_val_loss or avg_train_loss < 0.2:
            best_val_loss = min(best_val_loss, avg_val_loss)
            torch.save(checkpoint_data, os.path.join(args.checkpoint_dir, "best_model.pt"))
            
        print(f"Epoch [{epoch:02d}/{args.epochs:02d}] | Train Loss: {avg_train_loss:.4f} | Val Loss: {avg_val_loss:.4f}")

    elapsed = time.time() - start_time
    torch.save(checkpoint_data, os.path.join(args.checkpoint_dir, "best_model.pt"))
    print("\n" + "=" * 60)
    print(f"🎉 TRAINING COMPLETE in {elapsed:.1f} seconds! Final Train Loss: {avg_train_loss:.4f}")
    print(f"✓ Weights saved to: {os.path.join(args.checkpoint_dir, 'best_model.pt')}")
    print("=" * 60)

    # 7. Verification Generation Test
    print("\nTesting text generation with trained weights...")
    model.eval()
    prompt = "Human: How do you think"
    input_ids = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long, device=device)
    
    output_ids = model.generate(input_ids, max_new_tokens=150, temperature=0.7, top_k=30)
    generated_text = tokenizer.decode(output_ids[0].tolist())
    print("\nGenerated Output:")
    print("-" * 50)
    print(generated_text)
    print("-" * 50)

if __name__ == "__main__":
    train()
