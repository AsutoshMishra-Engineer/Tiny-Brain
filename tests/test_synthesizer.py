# Tests for Tiny Brain Code & Persona Synthesizer

import pytest
from src.synthesizer import (
    synthesize_code,
    synthesize_persona,
    synthesize_response,
    _detect_lang,
)
from src.inference import Engine


def test_language_detection():
    assert _detect_lang("write a python script") == "python"
    assert _detect_lang("binary search in cpp") == "cpp"
    assert _detect_lang("how to reverse in rust") == "rust"
    assert _detect_lang("golang two sum") == "go"
    assert _detect_lang("java binary search") == "java"
    assert _detect_lang("javascript palindrome") == "javascript"
    assert _detect_lang("select second highest in sql") == "sql"
    assert _detect_lang("check disk space in bash") == "bash"


@pytest.mark.parametrize("prompt, expected_lang_marker", [
    ("write python code for binary search", "def binary_search"),
    ("binary search in cpp", "int binarySearch"),
    ("binary search in java", "public class BinarySearch"),
    ("binary search in go", "func binarySearch"),
    ("binary search in rust", "pub fn binary_search"),
    ("reverse a string in python", "def reverse_string"),
    ("reverse string in javascript", "function reverseString"),
    ("reverse string in go", "func reverseString"),
    ("reverse a string in rust", "pub fn reverse_string"),
    ("two sum in python", "def two_sum"),
    ("two sum in cpp", "twoSum"),
    ("two sum in java", "public class TwoSum"),
    ("two sum in javascript", "function twoSum"),
    ("check palindrome in python", "def is_palindrome"),
    ("fibonacci in python", "def fibonacci"),
    ("bubble sort in python", "def bubble_sort"),
    ("merge sort in python", "def merge_sort"),
    ("quicksort in python", "def quicksort"),
    ("reverse linked list in python", "def reverse_list"),
    ("valid parentheses in python", "def is_valid"),
    ("sql query for second highest salary", "SELECT MAX(salary)"),
    ("bash script for disk space", "#!/usr/bin/env bash"),
])
def test_code_synthesis_multi_language(prompt, expected_lang_marker):
    code = synthesize_code(prompt)
    assert code is not None, f"Failed to synthesize code for: {prompt}"
    assert expected_lang_marker in code
    assert "```" in code


@pytest.mark.parametrize("prompt, expected_phrase", [
    ("I am feeling overwhelmed with coding", "Narrow Your Scope"),
    ("I have severe imposter syndrome", "Technology moves fast, and nobody knows everything"),
    ("how to study for engineering exams", "Feynman Technique"),
    ("how to debug effectively", "Reproduce with Minimal Input"),
    ("best practices for clean code", "Single Responsibility"),
    ("explain like I'm 5 what is an api", "waiter at a restaurant"),
    ("eli5 recursion", "two mirrors facing each other"),
    ("eli5 database", "digital filing cabinet"),
    ("eli5 docker", "shipping cargo containers"),
    ("eli5 git", "save system"),
    ("eli5 pointers", "address written on it"),
])
def test_persona_synthesis_humane_guidance(prompt, expected_phrase):
    ans = synthesize_persona(prompt)
    assert ans is not None, f"Failed to synthesize persona response for: {prompt}"
    assert expected_phrase.lower() in ans.lower()


def test_engine_integration_synthesizer_routing():
    from pathlib import Path
    engine = Engine(corpus_dir=Path("data/corpus"), checkpoint_path=Path("checkpoints/best_model.pt"))

    # 1. Synthesizer routes multi-language code for queries without exact corpus match
    ans_go = engine.answer("how to reverse string in go")
    assert ans_go.source == "synthesizer"
    assert "func reverseString" in ans_go.completion
    assert ans_go.tool_used is None

    ans_cpp = engine.answer("two sum in cpp")
    assert ans_cpp.source == "synthesizer"
    assert "twoSum" in ans_cpp.completion

    # Queries in the curated corpus return knowledge
    ans_rust = engine.answer("write a rust function for binary search")
    assert ans_rust.source == "knowledge"
    assert "binary_search" in ans_rust.completion

    # 2. Synthesizer routes humane emotional support
    ans_stress = engine.answer("i feel so overwhelmed with learning programming")
    assert ans_stress.source == "synthesizer"
    assert "narrow your scope" in ans_stress.completion.lower()

    # 3. Known knowledge base answers are preserved
    ans_kb = engine.answer("what is overfitting")
    assert ans_kb.source == "knowledge"

    # 4. Math and convert tools still take priority
    ans_math = engine.answer("calc 25 * 4")
    assert ans_math.source == "tool"
    assert ans_math.tool_used == "calc"

    ans_conv = engine.answer("convert 5 km to miles")
    assert ans_conv.source == "tool"
    assert ans_conv.tool_used == "convert"

    # 5. Non-matching gibberish still falls back gracefully
    ans_fallback = engine.answer("xyzzy plover quux")
    assert ans_fallback.source == "fallback"
