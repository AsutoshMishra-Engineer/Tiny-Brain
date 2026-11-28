# Tiny Brain command-line chat.
#
#   venv\Scripts\python.exe -m src.generate                       # interactive chat
#   venv\Scripts\python.exe -m src.generate --prompt "What is AI?"
#   venv\Scripts\python.exe -m src.generate --no-knowledge        # neural model only

import argparse
import sys

from src.inference import Engine


def main(argv=None):
    p = argparse.ArgumentParser(description="Chat with Tiny Brain")
    p.add_argument("--prompt", type=str, help="Ask one question and exit")
    p.add_argument("--checkpoint", type=str, help="Path to weights file (default checkpoints/best_model.pt)")
    p.add_argument("--max_tokens", type=int, default=200, help="Max characters to generate")
    p.add_argument("--temperature", type=float, default=0.0, help="0 = most likely answer, higher = more varied")
    p.add_argument("--top_k", type=int, default=None, help="Sample from the k most likely characters")
    p.add_argument("--no-knowledge", action="store_true", help="Skip the knowledge base and use only the neural model")
    p.add_argument("--allow-generated", action="store_true",
                   help="When no curated answer matches, show the neural model's text instead of a fallback")
    args = p.parse_args(argv)

    engine = Engine(checkpoint_path=args.checkpoint)
    if engine.model_loaded:
        print(f"Tiny Brain ready: {engine.info['parameters']:,} parameters, "
              f"{len(engine.knowledge.pairs)} knowledge entries.")
    else:
        print(f"Neural model not loaded ({engine.load_error}). Only knowledge-base answers are available.")

    def ask(q: str) -> None:
        a = engine.answer(q, args.max_tokens, args.temperature, args.top_k, not args.no_knowledge,
                          args.allow_generated)
        print(f"Tiny Brain [{a.source}]: {a.completion}")
        if a.suggestions:
            print("  Related: " + " | ".join(a.suggestions))

    if args.prompt:
        ask(args.prompt)
        return 0

    print("Type a question, or 'quit' to exit.")
    while True:
        try:
            q = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if q.lower() in {"quit", "exit", "q"}:
            break
        if q:
            ask(q)
    return 0


if __name__ == "__main__":
    sys.exit(main())
