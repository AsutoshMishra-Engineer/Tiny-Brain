# Tiny Brain Training Engine
# Trains the Transformer from scratch on every .txt file in data/corpus.
#
#   venv\Scripts\python.exe -m src.train                 # defaults
#   venv\Scripts\python.exe -m src.train --max_minutes 10

import argparse
import math
import os
import time
from pathlib import Path

import torch
from torch.optim import AdamW

from src.dataset import get_batch, load_training_text, split_train_val
from src.model import TinyBrain
from src.tokenizer import Tokenizer

ROOT = Path(__file__).resolve().parent.parent


def get_args(argv=None):
    p = argparse.ArgumentParser(description="Train Tiny Brain Language Model")
    p.add_argument("--data", type=str, default=str(ROOT / "data" / "corpus"), help="Corpus folder (or a single .txt file)")
    p.add_argument("--vocab_path", type=str, default=str(ROOT / "data" / "vocab.json"), help="Where to save the vocabulary")
    p.add_argument("--checkpoint_dir", type=str, default=str(ROOT / "checkpoints"), help="Where to save weights")
    p.add_argument("--max_steps", type=int, default=2500, help="Maximum optimizer steps")
    p.add_argument("--max_minutes", type=float, default=45, help="Stop after this many minutes (0 = no limit)")
    p.add_argument("--eval_interval", type=int, default=200, help="Evaluate and checkpoint every N steps")
    p.add_argument("--eval_batches", type=int, default=20, help="Validation batches per evaluation")
    p.add_argument("--patience", type=int, default=5, help="Stop after N evaluations without val improvement (0 = off)")
    p.add_argument("--batch_size", type=int, default=32)
    p.add_argument("--block_size", type=int, default=128, help="Context window length (characters)")
    p.add_argument("--d_model", type=int, default=192, help="Embedding dimension")
    p.add_argument("--n_head", type=int, default=6, help="Number of attention heads")
    p.add_argument("--n_layer", type=int, default=4, help="Number of transformer layers")
    p.add_argument("--dropout", type=float, default=0.15)
    p.add_argument("--lr", type=float, default=2e-3, help="Peak learning rate")
    p.add_argument("--warmup_steps", type=int, default=100)
    p.add_argument("--weight_decay", type=float, default=0.1)
    p.add_argument("--val_fraction", type=float, default=0.1)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args(argv)

    # Fail fast with clear messages instead of a traceback halfway through.
    for name in ("max_steps", "eval_interval", "eval_batches", "batch_size", "block_size", "d_model", "n_head", "n_layer"):
        if getattr(args, name) < 1:
            p.error(f"--{name} must be at least 1")
    if args.d_model % args.n_head != 0:
        p.error(f"--d_model ({args.d_model}) must be divisible by --n_head ({args.n_head})")
    if not 0 <= args.dropout < 1:
        p.error("--dropout must be in [0, 1)")
    if not 0 < args.val_fraction < 0.5:
        p.error("--val_fraction must be between 0 and 0.5")
    if not Path(args.data).exists():
        p.error(f"--data path not found: {args.data}")
    return args


def lr_at(step: int, args) -> float:
    """Linear warmup, then cosine decay to 10% of the peak learning rate."""
    if step < args.warmup_steps:
        return args.lr * (step + 1) / args.warmup_steps
    progress = (step - args.warmup_steps) / max(1, args.max_steps - args.warmup_steps)
    return args.lr * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * min(1.0, progress))))


@torch.no_grad()
def estimate_loss(model, data, args, generator) -> float:
    model.eval()
    losses = []
    for _ in range(args.eval_batches):
        x, y = get_batch(data, args.batch_size, args.block_size, generator)
        losses.append(model(x, targets=y)[1].item())
    model.train()
    return sum(losses) / len(losses)


def _safe_save(obj, target: Path):
    target = Path(target)
    tmp = target.with_name(f"{target.name}.tmp")
    torch.save(obj, tmp)
    for attempt in range(5):
        try:
            if target.exists():
                os.replace(tmp, target)
            else:
                os.rename(tmp, target)
            return
        except (PermissionError, OSError):
            time.sleep(0.2)
    os.replace(tmp, target)


def train(argv=None):
    args = get_args(argv)
    torch.manual_seed(args.seed)
    torch.set_num_threads(min(4, os.cpu_count() or 4))  # fastest on a 12-thread laptop CPU in benchmarks

    # 1. Tokenizer: fixed printable-ASCII vocabulary, so data edits never change it.
    tokenizer = Tokenizer()
    tokenizer.fit_printable()
    tokenizer.save(args.vocab_path)

    # 2. Model (built first so the corpus placeholders can be filled with its real size).
    config = {
        "vocab_size": tokenizer.vocab_size, "block_size": args.block_size,
        "d_model": args.d_model, "n_head": args.n_head, "n_layer": args.n_layer,
    }
    model = TinyBrain(**config, dropout=args.dropout)
    n_params = model.get_num_params()
    facts = {"params": f"{n_params:,}", "layers": args.n_layer, "heads": args.n_head,
             "d_model": args.d_model, "block_size": args.block_size, "vocab_size": tokenizer.vocab_size}

    # 3. Data
    text = load_training_text(args.data, facts)
    data = torch.tensor(tokenizer.encode(text), dtype=torch.long)
    train_data, val_data = split_train_val(data, args.val_fraction)
    if len(val_data) <= args.block_size or len(train_data) <= args.block_size:
        raise SystemExit(
            f"Corpus too small for --block_size {args.block_size}: train has {len(train_data)} and "
            f"validation has {len(val_data)} characters. Add more text or lower --block_size."
        )
    unk = int((data == tokenizer.unk_id).sum())

    print("=" * 64)
    print("TINY BRAIN TRAINING")
    print("=" * 64)
    print(f"Corpus      : {args.data}  ({len(text):,} characters, {unk} unknown)")
    print(f"Split       : {len(train_data):,} train / {len(val_data):,} validation characters")
    print(f"Model       : {n_params:,} parameters  (layers={args.n_layer}, heads={args.n_head}, d_model={args.d_model}, block={args.block_size})")
    print(f"Training    : up to {args.max_steps} steps, batch {args.batch_size}, lr {args.lr}"
          + (f", time limit {args.max_minutes} min" if args.max_minutes else ""))

    optimizer = AdamW(model.parameters(), lr=args.lr, weight_decay=args.weight_decay, betas=(0.9, 0.95))
    ckpt_dir = Path(args.checkpoint_dir)
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    gen = torch.Generator().manual_seed(args.seed)
    eval_gen_seed = args.seed + 1

    best_val, best_step, bad_evals = float("inf"), 0, 0
    running, start = 0.0, time.time()
    model.train()
    step = 0
    stop_reason = "max_steps reached"

    for step in range(1, args.max_steps + 1):
        for group in optimizer.param_groups:
            group["lr"] = lr_at(step - 1, args)
        x, y = get_batch(train_data, args.batch_size, args.block_size, gen)
        _, loss = model(x, targets=y)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()
        running += loss.item()

        last = step == args.max_steps
        out_of_time = args.max_minutes and (time.time() - start) / 60 >= args.max_minutes
        if step % args.eval_interval == 0 or last or out_of_time:
            n = step % args.eval_interval or args.eval_interval
            train_loss = running / n
            running = 0.0
            # Same validation windows every time, so evaluations are comparable.
            val_loss = estimate_loss(model, val_data, args, torch.Generator().manual_seed(eval_gen_seed))
            elapsed = time.time() - start
            improved = val_loss < best_val
            print(f"step {step:5d} | train {train_loss:.4f} | val {val_loss:.4f} | "
                  f"lr {optimizer.param_groups[0]['lr']:.2e} | {elapsed / 60:5.1f} min" + ("  * best" if improved else ""))

            meta = {"step": step, "train_loss": train_loss, "val_loss": val_loss, "config": config,
                    "vocab": tokenizer.char_to_id, "corpus_chars": len(text),
                    "trained_at": time.strftime("%Y-%m-%d %H:%M:%S")}
            # latest_model.pt keeps optimizer state (for inspection/resume); best_model.pt is weights only.
            _safe_save({**meta, "model_state_dict": model.state_dict(),
                        "optimizer_state_dict": optimizer.state_dict()}, ckpt_dir / "latest_model.pt")
            if improved:
                best_val, best_step, bad_evals = val_loss, step, 0
                _safe_save({**meta, "model_state_dict": model.state_dict()}, ckpt_dir / "best_model.pt")
            else:
                bad_evals += 1
            if args.patience and bad_evals >= args.patience:
                stop_reason = f"early stop: no validation improvement for {args.patience} evaluations"
                break
            if out_of_time:
                stop_reason = f"time limit of {args.max_minutes} min reached"
                break

    elapsed = time.time() - start
    print("=" * 64)
    print(f"Finished in {elapsed / 60:.1f} min after {step} steps ({stop_reason}).")
    print(f"Best validation loss {best_val:.4f} at step {best_step} -> {ckpt_dir / 'best_model.pt'}")
    print("=" * 64)

    # Quick sample from the best weights.
    best = TinyBrain.from_checkpoint(torch.load(ckpt_dir / "best_model.pt", map_location="cpu"))
    for q in ("What is machine learning?", "Why is the sky blue?"):
        prompt = f"Human: {q}\nTiny Brain:"
        ids = torch.tensor([tokenizer.encode(prompt)])
        out = best.generate(ids, max_new_tokens=200, temperature=0.0, stop_ids=[tokenizer.char_to_id["\n"]])
        print(f"Q: {q}\nA:{tokenizer.decode(out[0, ids.size(1):].tolist()).rstrip()}\n")


if __name__ == "__main__":
    train()
