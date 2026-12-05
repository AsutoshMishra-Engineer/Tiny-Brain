"""Fast corpus validator: checks ASCII, Human/Tiny Brain pairing, sentence bounds (1-3),
duplicate questions, forbidden vendor names, total Q&A count, and self-retrieval match."""
import re
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.knowledge import KnowledgeBase, normalize_query  # noqa: E402

CORPUS = ROOT / "data" / "corpus"


def count_sentences(text: str) -> int:
    t = re.sub(r"```.*?```", " CODE ", text)
    t = re.sub(r"`[^`]*`", "CODE", t)
    t = re.sub(r"\b([A-Z]\.\s*)+", "INITIAL ", t)
    t = re.sub(r"\d+\.\d+", "NUM", t)
    t = re.sub(r"([a-zA-Z0-9])!", r"\1_fact", t)
    t = re.sub(r"\b(e\.g\.|i\.e\.|vs\.|etc\.)", "ABBR", t, flags=re.I)
    t = re.sub(r"\.[a-zA-Z0-9]+", "EXT", t)
    return len([s.strip() for s in re.split(r"[.!?]+", t) if s.strip()])


def main() -> int:
    printable_ascii = set(string.printable)
    seen = {}
    errors = []
    total = 0

    for p in sorted(CORPUS.rglob("*.txt"), key=lambda x: x.as_posix()):
        lines = p.read_text(encoding="utf-8").splitlines()
        for ln, line in enumerate(lines, 1):
            for ch in line:
                if ch not in printable_ascii:
                    errors.append(f"{p.name}:{ln} non-printable char {ch!r}")
                    break
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                if not (stripped.startswith("Human: ") or stripped.startswith("Tiny Brain: ")):
                    errors.append(f"{p.name}:{ln} invalid line format: {stripped[:40]}")
        for i, raw in enumerate(lines):
            s = raw.strip()
            if not s.startswith("Human: "):
                continue
            if i + 1 >= len(lines) or not lines[i + 1].strip().startswith("Tiny Brain: "):
                errors.append(f"{p.name}:{i + 1} Human line without following Tiny Brain line")
                continue
            q = s[len("Human: "):].strip()
            a = lines[i + 1].strip()[len("Tiny Brain: "):].strip()
            total += 1
            nq = normalize_query(q)
            if nq in seen:
                errors.append(f"{p.name}:{i + 1} duplicate question {q!r} (first in {seen[nq]})")
            else:
                seen[nq] = p.name
            for vendor in ("openai", "anthropic", "chatgpt", "gemini", "claude"):
                if vendor in a.lower():
                    errors.append(f"{p.name}:{i + 1} mentions vendor {vendor}: {a[:40]}")
            sc = count_sentences(a)
            if not (1 <= sc <= 3):
                errors.append(f"{p.name}:{i + 1} sentence count {sc} not in [1, 3]: {a[:60]}")

    kb = KnowledgeBase.from_directory(CORPUS)
    misses = [
        f"{p.source}: {p.question!r} -> matched {m.question!r}" if (m := kb.find(p.question)) else f"{p.source}: {p.question!r} -> None"
        for p in kb.pairs
        if (m := kb.find(p.question)) is None or normalize_query(m.question) != normalize_query(p.question)
    ]
    print(f"Total valid pairs scanned: {total} | KB pairs: {len(kb.pairs)} | Errors: {len(errors)} | Retrieval misses: {len(misses)}")
    for e in errors[:25]:
        print("ERROR:", e)
    for m in misses[:25]:
        print("MISS:", m)
    return 1 if (errors or misses) else 0


if __name__ == "__main__":
    raise SystemExit(main())
