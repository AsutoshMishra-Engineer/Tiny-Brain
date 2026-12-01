#!/usr/bin/env python3
"""
Tiny Brain Automated Dataset Importer & Cleaner Pipeline.

Ingests external Q&A and conversational datasets (JSON, JSONL, CSV),
cleans and normalizes them into Tiny Brain's strict corpus standards:
  - 100% printable ASCII
  - 1 to 3 concise, self-contained sentences per answer
  - Strict 'Human: ...\\nTiny Brain: ...\\n\\n' structure
  - Automatic deduplication against existing corpus pairs
  - Zero third-party vendor mentions (OpenAI, ChatGPT, Anthropic, etc.)

Usage examples:
  python -m scripts.import_dataset --input raw_data.jsonl --output data/corpus/21_imported_topic.txt --max_pairs 50
  python -m scripts.import_dataset --input questions.csv --dry_run --max_pairs 5
"""

import argparse
import csv
import json
import os
import re
import string
import unicodedata
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "data" / "corpus"

# Known field names across open-source datasets (Dolly, Alpaca, OASST, SQuAD, etc.)
QUESTION_FIELDS = ["question", "instruction", "prompt", "input", "query", "user", "human"]
ANSWER_FIELDS = ["answer", "response", "output", "completion", "target", "assistant", "tiny_brain"]

# Common unicode replacements to maintain printable ASCII
UNICODE_MAP = {
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"',
    "\u2013": "-", "\u2014": "--", "\u2026": "...", "\u00a0": " ",
    "\u2022": "*", "\u2010": "-", "\u2011": "-", "\u2012": "-",
    "\u00b0": " degrees", "\u00b1": "+/-", "\u00d7": "*", "\u00f7": "/",
}

FORBIDDEN_VENDORS = ["openai", "chatgpt", "anthropic", "claude", "gemini", "as an ai language model"]


def clean_to_ascii(text: str) -> str:
    """Convert text to printable ASCII, translating common symbols and stripping unknown bytes."""
    for uni, asc in UNICODE_MAP.items():
        text = text.replace(uni, asc)
    # Decompose any remaining unicode accents (e.g. cafe -> cafe)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    # Ensure all chars are strictly printable ASCII
    printable = set(string.printable)
    return "".join(ch for ch in text if ch in printable)


def split_sentences(text: str) -> List[str]:
    """Split text into sentences, protecting abbreviations and technical terms."""
    t = text.strip()
    t = re.sub(r"\b([A-Z]\.\s*)+", "INITIAL ", t)
    t = re.sub(r"\d+\.\d+", lambda m: m.group(0).replace(".", "_DOT_"), t)
    t = re.sub(r"\b(e\.g\.|i\.e\.|vs\.|etc\.|Fig\.|approx\.)", lambda m: m.group(0).replace(".", "_DOT_"), t, flags=re.I)
    t = re.sub(r"\.[a-zA-Z0-9]+", lambda m: m.group(0).replace(".", "_EXT_"), t)
    
    raw_sentences = [s.strip() for s in re.split(r"[.!?]+", t) if s.strip()]
    cleaned_sentences = []
    for s in raw_sentences:
        s = s.replace("_DOT_", ".").replace("_EXT_", ".")
        if s:
            cleaned_sentences.append(s)
    return cleaned_sentences


def format_answer_sentences(raw_answer: str, max_sentences: int = 3) -> Optional[str]:
    """Format and bound the answer to 1-3 crisp sentences."""
    # Strip common boilerplate
    clean = re.sub(r"^(?:answer|response|tiny brain|output):\s*", "", raw_answer.strip(), flags=re.I)
    clean = re.sub(r"\s+", " ", clean).strip()

    sentences = split_sentences(clean)
    if not sentences:
        return None

    # Take between 1 and max_sentences
    selected = sentences[:max_sentences]
    formatted = ". ".join(selected).strip()
    if formatted and formatted[-1] not in ".!?":
        formatted += "."
    return formatted


def clean_question(raw_question: str) -> Optional[str]:
    """Clean question text and ensure it forms a valid prompt."""
    clean = re.sub(r"^(?:question|human|prompt|user|query):\s*", "", raw_question.strip(), flags=re.I)
    clean = re.sub(r"\s+", " ", clean).strip()
    if not clean:
        return None
    if clean[-1] not in "?!.":
        clean += "?"
    return clean


def normalize_query_str(q: str) -> str:
    """Normalize query for deduplication checking."""
    s = q.lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return " ".join(s.split())


def load_existing_corpus_questions(corpus_dir: Path = CORPUS_DIR) -> Set[str]:
    """Load and index all existing question signatures in the corpus."""
    seen = set()
    if not corpus_dir.exists():
        return seen
    for p in sorted(corpus_dir.rglob("*.txt"), key=lambda p: p.as_posix()):
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("Human: "):
                q = line[len("Human: "):].strip()
                seen.add(normalize_query_str(q))
    return seen


def find_matching_field(record: dict, field_candidates: List[str]) -> Optional[str]:
    """Find the best matching field from a dictionary."""
    for f in field_candidates:
        if f in record and record[f]:
            return str(record[f])
        # Case-insensitive search
        for k, v in record.items():
            if k.lower() == f.lower() and v:
                return str(v)
    return None


def read_records_from_file(file_path: Path) -> Iterator[Tuple[str, str]]:
    """Yield raw (question, answer) tuples from JSON, JSONL, or CSV."""
    ext = file_path.suffix.lower()

    if ext == ".jsonl":
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    q = find_matching_field(data, QUESTION_FIELDS)
                    a = find_matching_field(data, ANSWER_FIELDS)
                    if q and a:
                        yield q, a
                except json.JSONDecodeError:
                    continue

    elif ext == ".json":
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            data = json.load(f)
            records = data if isinstance(data, list) else data.get("data", data.get("rows", []))
            for item in records:
                if isinstance(item, dict):
                    q = find_matching_field(item, QUESTION_FIELDS)
                    a = find_matching_field(item, ANSWER_FIELDS)
                    if q and a:
                        yield q, a

    elif ext in (".csv", ".tsv"):
        delimiter = "\t" if ext == ".tsv" else ","
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            for row in reader:
                q = find_matching_field(row, QUESTION_FIELDS)
                a = find_matching_field(row, ANSWER_FIELDS)
                if q and a:
                    yield q, a


def import_and_clean_pairs(input_path: Path, max_pairs: int = 50,
                           existing_questions: Optional[Set[str]] = None,
                           topic_filter: Optional[str] = None) -> List[Tuple[str, str]]:
    """Process input file and return validated, sanitized Q&A pairs."""
    seen_questions = set(existing_questions or load_existing_corpus_questions())
    valid_pairs: List[Tuple[str, str]] = []

    for raw_q, raw_a in read_records_from_file(input_path):
        if len(valid_pairs) >= max_pairs:
            break

        # Filter by keyword if requested
        if topic_filter:
            kw = topic_filter.lower()
            if kw not in raw_q.lower() and kw not in raw_a.lower():
                continue

        # Vendor check
        lower_both = (raw_q + " " + raw_a).lower()
        if any(v in lower_both for v in FORBIDDEN_VENDORS):
            continue

        # ASCII sanitization
        ascii_q = clean_to_ascii(raw_q)
        ascii_a = clean_to_ascii(raw_a)

        # Question and Answer formatting
        q = clean_question(ascii_q)
        a = format_answer_sentences(ascii_a, max_sentences=3)

        if not q or not a:
            continue

        # Sentence bounds check: 1 to 3 sentences
        sentences = split_sentences(a)
        if not (1 <= len(sentences) <= 3):
            continue

        # Length safety: block sizes in Tiny Brain are 128 chars, so max answer ~400 chars
        if len(q) > 250 or len(a) > 500 or len(a) < 20:
            continue

        # Deduplication check
        norm = normalize_query_str(q)
        if norm in seen_questions:
            continue

        seen_questions.add(norm)
        valid_pairs.append((q, a))

    return valid_pairs


def main():
    p = argparse.ArgumentParser(description="Tiny Brain Automated Dataset Importer & Cleaner")
    p.add_argument("--input", type=str, required=True, help="Path to input JSON, JSONL, or CSV file")
    p.add_argument("--output", type=str, help="Destination .txt file in data/corpus/ (e.g. data/corpus/21_imported.txt)")
    p.add_argument("--max_pairs", type=int, default=50, help="Maximum number of pairs to extract")
    p.add_argument("--topic", type=str, help="Optional topic/keyword filter")
    p.add_argument("--append", action="store_true", help="Append to destination file if it exists")
    p.add_argument("--dry_run", action="store_true", help="Print extracted pairs without writing to disk")
    args = p.parse_args()

    input_file = Path(args.input)
    if not input_file.exists():
        raise SystemExit(f"Input file not found: {input_file}")

    print(f"Ingesting: {input_file.name} (max {args.max_pairs} pairs)...")
    pairs = import_and_clean_pairs(input_file, max_pairs=args.max_pairs, topic_filter=args.topic)
    print(f"Found and cleaned {len(pairs)} high-quality, deduplicated Q&A pairs.")

    if args.dry_run or not args.output:
        print("\n--- Dry Run Sample (first 3 pairs) ---")
        for i, (q, a) in enumerate(pairs[:3], 1):
            print(f"[{i}]\nHuman: {q}\nTiny Brain: {a}\n")
        return

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    mode = "a" if args.append and output_path.exists() else "w"

    with open(output_path, mode, encoding="utf-8") as f:
        if mode == "w":
            topic_title = args.topic.capitalize() if args.topic else "Imported Dataset"
            f.write(f"# Tiny Brain Knowledge Base - {topic_title}\n\n")
        for q, a in pairs:
            f.write(f"Human: {q}\nTiny Brain: {a}\n\n")

    print(f"Successfully saved {len(pairs)} pairs to {output_path} (mode: {'append' if mode == 'a' else 'create'}).")


if __name__ == "__main__":
    main()
