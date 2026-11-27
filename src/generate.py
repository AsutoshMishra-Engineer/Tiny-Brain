# Tiny Brain CLI Generation Tool
# Load trained weights and test interactive prompts from the terminal.

import argparse
import os
import torch
from src.tokenizer import Tokenizer
from src.model import TinyBrain

def main():
    parser = argparse.ArgumentParser(description="Generate text using Tiny Brain")
    parser.add_argument("--checkpoint", type=str, default="checkpoints/best_model.pt", help="Path to weights file")
    parser.add_argument("--vocab", type=str, default="data/vocab.json", help="Path to vocab file")
    parser.add_argument("--prompt", type=str, default="Human: What is Tiny Brain?\nTiny Brain:", help="Input prompt")
    parser.add_argument("--max_tokens", type=int, default=150, help="Max tokens to generate")
    parser.add_argument("--temperature", type=float, default=0.7, help="Sampling temperature")
    parser.add_argument("--top_k", type=int, default=40, help="Top-k filtering limit")
    args = parser.parse_args()

    if not os.path.exists(args.checkpoint):
        print(f"Error: Checkpoint '{args.checkpoint}' not found. Please train the model first.")
        return

    # Load tokenizer
    tokenizer = Tokenizer(args.vocab)
    print(f"✓ Loaded vocabulary with {tokenizer.vocab_size} tokens")

    # Load model checkpoint
    device = torch.device("cpu")
    checkpoint = torch.load(args.checkpoint, map_location=device)
    config = checkpoint["config"]

    model = TinyBrain(
        vocab_size=config["vocab_size"],
        block_size=config["block_size"],
        d_model=config["d_model"],
        n_head=config["n_head"],
        n_layer=config["n_layer"]
    ).to(device)

    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()
    print(f"✓ Model weights loaded successfully (Trained Epoch {checkpoint.get('epoch', '?')})")

    # Encode prompt
    input_ids = torch.tensor([tokenizer.encode(args.prompt)], dtype=torch.long, device=device)
    
    print("\n" + "=" * 50)
    print("PROMPT:")
    print(args.prompt)
    print("=" * 50)
    print("TINY BRAIN GENERATION:")
    
    output_ids = model.generate(
        input_ids,
        max_new_tokens=args.max_tokens,
        temperature=args.temperature,
        top_k=args.top_k
    )
    
    generated_text = tokenizer.decode(output_ids[0].tolist())
    print(generated_text)
    print("=" * 50)

if __name__ == "__main__":
    main()
