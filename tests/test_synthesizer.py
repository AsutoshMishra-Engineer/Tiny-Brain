# Tests for Tiny Brain Code & Persona Synthesizer

from pathlib import Path
import pytest
from src.synthesizer import (
    detect_coding_topic,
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
    ("kadane algorithm in python", "def max_subarray"),
    ("maximum subarray in cpp", "maxSubArray"),
    ("sliding window in python", "def length_of_longest_substring"),
    ("three sum in python", "def three_sum"),
    ("trapping rain water in cpp", "int trap"),
    ("detect cycle in linked list", "has_cycle"),
    ("invert binary tree in javascript", "function invertTree"),
    ("level order traversal in python", "def level_order"),
    ("number of islands in python", "def num_islands"),
    ("coin change in javascript", "function coinChange"),
    ("longest increasing subsequence in cpp", "lengthOfLIS"),
    ("dijkstra algorithm in python", "def dijkstra"),
    ("sql query with dense_rank window", "DENSE_RANK()"),
    ("bash script for disk alert", "DISK_USAGE"),
    ("write a simple calculator in python", "def calculate"),
    ("simple calculator in cpp", "calculate(double a, char op, double b)"),
    ("simple calculator in javascript", "function calculate"),
    ("calculator program in java", "public class SimpleCalculator"),
    ("fibonacci series in python", "def fibonacci"),
    ("factorial in javascript", "function factorial"),
    ("valid parentheses in python", "def is_valid"),
    ("check prime number in cpp", "bool isPrime"),
    ("merge sort in python", "def merge_sort"),
    ("quick sort in cpp", "void quickSort"),
    ("valid anagram in javascript", "function isAnagram"),
    ("lru cache in python", "class LRUCache"),
    ("trie in cpp", "class Trie"),
    ("matrix multiplication in python", "def multiply_matrices"),
    ("bfs traversal in python", "def bfs"),
    ("dfs traversal in cpp", "dfs(const std::vector"),
    ("gcd of two numbers in python", "def gcd"),
    ("fast power in javascript", "function myPow"),
    ("find missing number in python", "def missing_number"),
    ("min stack in cpp", "class MinStack"),
])
def test_code_synthesis_multi_language(prompt, expected_lang_marker):
    code = synthesize_code(prompt)
    assert code is not None, f"Failed to synthesize code for: {prompt}"
    assert expected_lang_marker in code
    assert "```" in code
    # Check that universal structured sections are always present
    assert "### Intuition & Approach" in code
    assert "- **Time Complexity**:" in code
    assert "- **Space Complexity**:" in code
    assert "### Example Walkthrough" in code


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
    engine = Engine(corpus_dir=Path("data/corpus"), checkpoint_path=Path("checkpoints/best_model.pt"))

    # 1. Synthesizer routes multi-language code for queries without exact corpus match
    ans_go = engine.answer("how to reverse string in go")
    assert ans_go.source == "synthesizer"
    assert "func reverseString" in ans_go.completion
    assert ans_go.tool_used is None
    assert "### Intuition & Approach" in ans_go.completion
    assert "- **Time Complexity**:" in ans_go.completion

    ans_three_sum = engine.answer("three sum in python")
    assert ans_three_sum.source == "synthesizer"
    assert "three_sum" in ans_three_sum.completion
    assert "### Intuition & Approach" in ans_three_sum.completion

    # 2. Queries in the curated corpus return knowledge
    ans_rust = engine.answer("write a rust function for binary search")
    assert ans_rust.source == "knowledge"
    assert "binary_search" in ans_rust.completion

    # 3. Synthesizer routes humane emotional support
    ans_stress = engine.answer("i feel so overwhelmed with learning programming")
    assert ans_stress.source == "synthesizer"
    assert "narrow your scope" in ans_stress.completion.lower()

    # 4. Known knowledge base answers are preserved
    ans_kb = engine.answer("what is overfitting")
    assert ans_kb.source == "knowledge"

    # 5. Math and convert tools still take priority
    ans_math = engine.answer("calc 25 * 4")
    assert ans_math.source == "tool"
    assert ans_math.tool_used == "calc"

    ans_conv = engine.answer("convert 5 km to miles")
    assert ans_conv.source == "tool"
    assert ans_conv.tool_used == "convert"

    # 6. Non-matching gibberish still falls back gracefully
    ans_fallback = engine.answer("xyzzy plover quux")
    assert ans_fallback.source == "fallback"


def test_batch_4_and_batch_5_topics_routing():
    from src.synthesizer import detect_coding_topic, synthesize_code

    topics = [
        ("how to scrape a web page with python", "web_scraper"),
        ("how to hash passwords safely with pbkdf2", "password_hashing"),
        ("concurrent tasks with asyncio and async await", "async_concurrency"),
        ("parse command line arguments with argparse", "cli_arg_parser"),
        ("implement singleton pattern in python", "singleton_pattern"),
        ("factory pattern in python", "factory_pattern"),
        ("how to implement an lru cache", "lru_cache"),
        ("explain graph traversal with bfs and dfs", "graph_traversal"),
        ("dijkstra shortest path algorithm", "dijkstra_shortest_path"),
        ("find top k frequent elements in list", "top_k_frequent"),
        ("how to build a token bucket rate limiter", "rate_limiter"),
        ("thread-safe producer consumer queue bounded buffer", "producer_consumer"),
        ("how to generate all subsets with backtracking", "subsets_backtracking"),
        ("find edit distance between two strings", "edit_distance"),
        ("find diameter of binary tree", "binary_tree_diameter"),
        ("lowest common ancestor of binary tree", "lowest_common_ancestor"),
        ("topological sort using kahns algorithm", "topological_sort"),
        ("in-memory ttl cache with expiry", "ttl_cache"),
    ]

    for q, expected in topics:
        topic = detect_coding_topic(q)
        assert topic == expected, f"Failed detection for '{q}': got {topic}, expected {expected}"
        code = synthesize_code(q)
        assert code is not None, f"Synthesis returned None for '{q}'"
        assert "```" in code, f"Missing code block in synthesis for '{q}'"


def test_batch_7_graph_interval_tree_solutions():
    queries = [
        ("union find disjoint set in python", "union_find_dsu"),
        ("n queens backtracking solver in javascript", "n_queens"),
        ("merge overlapping intervals in python", "merge_intervals"),
        ("cycle detection in directed graph", "course_schedule_cycle"),
        ("segment tree range sum query", "segment_tree"),
        ("floyd warshall all pairs shortest path", "floyd_warshall"),
    ]
    for q, expected in queries:
        topic = detect_coding_topic(q)
        assert topic == expected, f"Failed detection for '{q}': got {topic}, expected {expected}"
        code = synthesize_code(q)
        assert code is not None and "```" in code, f"Synthesis failed for '{q}'"
