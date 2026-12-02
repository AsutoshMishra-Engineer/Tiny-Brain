# Tests for input normalization, the privacy-safe status reply and the unified output formatter.
from pathlib import Path

import pytest

from src.conversation import detect_code_answer
from src.formatter import format_clean_response
from src.inference import STATUS_ANSWER, Engine, _normalize_user_input, find_last_topic
from src.synthesizer import synthesize_code, synthesize_simplification
from src.theory import detect_theory_answer, synthesize_theory, synthesize_theory_simple, synthesize_theory_why

engine = Engine(corpus_dir=Path("data/corpus"), checkpoint_path=Path("checkpoints/best_model.pt"))


# ---------------------------------------------------------------- input normalization

@pytest.mark.parametrize("raw,clean", [
    ("solve 2x \u2212 4 = 0", "solve 2x - 4 = 0"),
    ("derivative of x\u00b2", "derivative of x^2"),
    ("integrate x\u00b3 + 2x", "integrate x^3 + 2x"),
    ("6 \u00d7 7", "6 * 7"),
    ("84 \u00f7 2", "84 / 2"),
    ("area = \u03c0r\u00b2", "area = pir^2"),
    ("10\u207b\u00b3 seconds", "10^-3 seconds"),
    ("\u201cquoted\u201d and it\u2019s", '"quoted" and it\'s'),
    ("a \u2013 b \u2014 c", "a - b - c"),
    ("what   is \t  recursion  ", "what is recursion"),
    ("zero\u200bwidth\u00a0space", "zerowidth space"),
])
def test_unicode_and_whitespace_normalization(raw, clean):
    assert _normalize_user_input(raw) == clean


def test_newlines_and_code_fences_are_preserved():
    raw = "fix this:\n```python\ndef f(x):\n    return  x  *  2\n```\nthanks   a lot"
    assert _normalize_user_input(raw) == "fix this:\n```python\ndef f(x):\n    return  x  *  2\n```\nthanks a lot"


def test_engine_solves_unicode_math():
    eq = engine.answer("solve 2x \u2212 4 = 0")
    assert eq.tool_used == "math" and "x = 2" in eq.completion
    d = engine.answer("derivative of x\u00b2")
    assert d.tool_used == "math" and "2x" in d.completion
    assert engine.answer("6 \u00d7 7").completion == "**Result:** 42"


# ---------------------------------------------------------------- privacy-safe status

@pytest.mark.parametrize("prompt", ["system status", "parameters count", "model stats", "engine status"])
def test_status_does_not_reveal_internals(prompt):
    a = engine.answer(prompt)
    assert a.tool_used == "system" and a.completion == STATUS_ANSWER
    low = a.completion.lower()
    for leak in ("parameter", "1,8", "file", "cpu", "device", "checkpoint", "pytorch", "torch",
                 "knowledge base", "q&a", "pairs", "layer", "vocab"):
        assert leak not in low, leak


# ---------------------------------------------------------------- output formatter

@pytest.mark.parametrize("raw,clean", [
    ("Certainly! A stack is a LIFO structure.", "A stack is a LIFO structure."),
    ("Sure, here is the answer: a queue is FIFO.", "A queue is FIFO."),
    ("Of course. Recursion is a function calling itself.", "Recursion is a function calling itself."),
    ("As an AI language model, I think binary search is fast.", "I think binary search is fast."),
    ("Sure.", "Sure."),  # nothing would be left, so it is kept
    ("Surely you know it.", "Surely you know it."),  # not a filler opener
])
def test_filler_openers_are_removed(raw, clean):
    assert format_clean_response(raw, "knowledge", None) == clean


def test_tool_replies_are_labelled():
    assert format_clean_response("Calculated result: 42", "tool", "calc") == "**Result:** 42"
    assert format_clean_response("Conversion result: 10 km = 6.214 miles", "tool", "convert") == \
        "**Conversion:** 10 km = 6.214 miles"
    assert engine.answer("convert 10 km to miles").completion.startswith("**Conversion:**")


def test_spacing_around_headings_and_code_blocks():
    raw = ("### Title\nIntro line.   \n#### Section\n- a\n- b\n\n\n\nText before code\n```python\n"
           "x = 1   \n\n\ny = 2\n```\nAfter code\n\n\n")
    out = format_clean_response(raw, "synthesizer", None)
    assert out == ("### Title\nIntro line.\n\n#### Section\n- a\n- b\n\nText before code\n\n```python\n"
                   "x = 1   \n\n\ny = 2\n```\n\nAfter code")


def test_numbered_steps_with_detail_lines_are_not_split():
    raw = "#### Steps:\n1. **First**:\n   detail one\n2. **Second**:\n   detail two"
    assert format_clean_response(raw, "tool", "math") == raw


def test_single_line_curated_answers_are_unchanged():
    text = "Use a loop: ```python\\nfor i in range(3):\\n    print(i)``` Example: it prints 0, 1, 2."
    assert format_clean_response(text, "knowledge", None) == text


def test_follow_up_headings_survive_formatting():
    code = synthesize_code("binary search in python")
    for text in (code, synthesize_simplification("binary_search")):
        out = format_clean_response(text, "synthesizer", None)
        assert out.split("\n", 1)[0] == text.strip().split("\n", 1)[0]
        assert detect_code_answer(out) == "binary_search"
        assert out.count("```") == text.count("```")
    for gen in (synthesize_theory, synthesize_theory_simple, synthesize_theory_why):
        out = format_clean_response(gen("ohms_law"), "theory", "theory")
        assert detect_theory_answer(out) == "ohms_law"


def test_engine_answers_still_chain_after_formatting():
    first = engine.answer("binary search in python")
    history = [{"role": "user", "content": "binary search in python"},
               {"role": "assistant", "content": first.completion}]
    assert find_last_topic(history) == ("code", "binary_search")
    why = engine.answer("why?", history=history)
    assert why.completion.startswith("### Why It Works: Binary Search")


def test_streamed_text_matches_the_final_answer():
    chunks, final = [], None
    for item in engine.stream("Calculate 6 * 7"):
        if isinstance(item, str):
            chunks.append(item)
        else:
            final = item
    assert "".join(chunks) == final.completion == "**Result:** 42"
