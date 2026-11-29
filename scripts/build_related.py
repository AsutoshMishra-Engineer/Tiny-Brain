"""
Builds web/related.json: for every corpus question, up to 3 closely related questions from the
knowledge base. The web UI shows them as follow-up chips under each answer, so every chip sends
a question Tiny Brain can actually answer.

Run after changing data/corpus (it takes a few seconds):
    venv\\Scripts\\python.exe scripts\\build_related.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.knowledge import KnowledgeBase, normalize_query, tokenize  # noqa: E402

MIN_SCORE = 0.3      # below this, questions are only loosely related
MAX_CHIPS = 3


def build():
    kb = KnowledgeBase.from_directory(ROOT / "data" / "corpus")
    questions = [p.question for p in kb.pairs]
    norm = [normalize_query(q) for q in questions]
    related = []
    for i, q in enumerate(questions):
        picks = []
        # Greetings and tiny small talk ("hi", "thanks") have no meaningful neighbours.
        if not tokenize(q) or len(norm[i]) < 8:
            related.append(picks)
            continue
        for score, j in kb.rank(q, k=12):
            if score < MIN_SCORE or len(picks) == MAX_CHIPS:
                break
            if j == i or norm[j] == norm[i] or any(norm[j] == norm[k] for k in picks):
                continue
            # Only keep a chip if asking it really returns that entry, not something else.
            m = kb.find(questions[j])
            if m is None or normalize_query(m.question) != norm[j]:
                continue
            picks.append(j)
        related.append(picks)
    out = {"version": 1, "questions": questions, "related": related}
    path = ROOT / "web" / "related.json"
    path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    with_two = sum(1 for r in related if len(r) >= 2)
    print(f"{len(questions)} questions; {with_two} have at least 2 follow-ups; "
          f"{path.stat().st_size // 1024} KB written to {path.relative_to(ROOT)}")


if __name__ == "__main__":
    build()
