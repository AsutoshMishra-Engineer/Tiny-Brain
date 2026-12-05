# Tests for Multi-Code Backup, Simplification, Greetings, and Auth Endpoints
import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from deploy.app import auth_signup, auth_signin, AuthSignupRequest, AuthSigninRequest, GenerateRequest
from src.inference import Engine
from src.synthesizer import (
    synthesize_code,
    synthesize_simplification,
    detect_coding_topic,
    SOLUTIONS
)

engine = Engine()


def test_detect_coding_topics():
    assert detect_coding_topic("write binary search in python") == "binary_search"
    assert detect_coding_topic("how to solve two sum") == "two_sum"
    assert detect_coding_topic("can you write a simple calculator") == "simple_calculator"
    assert detect_coding_topic("check palindrome in javascript") == "palindrome"
    assert detect_coding_topic("bubble sort in cpp") == "bubble_sort"
    assert detect_coding_topic("linear search algorithm") == "linear_search"
    assert detect_coding_topic("reverse linked list code") == "reverse_linked_list"


def test_multi_code_backup_solutions():
    res = synthesize_code("binary search in python")
    assert res is not None
    assert "Approach 1: Optimal / Standard Method" in res
    assert "Approach 2: Alternative / Beginner-Friendly Method" in res
    assert "Example Walkthrough" in res
    assert "Reply with" not in res  # no suggested-prompt footer; answers stay plain


def test_synthesize_simplification():
    simp = synthesize_simplification("binary_search")
    assert simp is not None
    assert "Simplified Beginner Version" in simp
    assert "def simple_binary_search" in simp

    simp_calc = synthesize_simplification("simple_calculator")
    assert simp_calc is not None
    assert "def simple_calculator" in simp_calc


def test_inference_simplification_routing():
    # Calling engine with "simplify" after a binary search question in history
    history = [
        {"role": "user", "content": "how does binary search work in python?"},
        {"role": "assistant", "content": "Here is binary search..."}
    ]
    ans = engine.answer("can you simplify this code?", history=history)
    assert ans.source in ("simplifier", "synthesizer")
    assert "Simplified Beginner Version" in ans.completion


def test_inference_topic_end_command():
    ans = engine.answer("end task")
    assert ans.completion.startswith("Yes, ask me what you want!")

    ans2 = engine.answer("new chat")
    assert ans2.completion.startswith("Yes, ask me what you want!")


def test_inference_personalized_greeting():
    ans = engine.answer("hello", user_name="Asutosh")
    assert "Hello Asutosh!" in ans.completion
    assert "Tiny Brains" in ans.completion


def test_auth_endpoints_six_character_password():
    # The request models keep the 6 character password rule.
    AuthSignupRequest(email="testuser@example.com", password="pass12", name="Asutosh")
    AuthSigninRequest(email="testuser@example.com", password="pass12")
    with pytest.raises(ValidationError):
        AuthSignupRequest(email="bad@example.com", password="12345", name="Bad")

    # The server has no user database, so it must never hand out a session for an unchecked
    # password: both routes answer 501 and the web UI falls back to its local accounts.
    for handler in (auth_signup, auth_signin):
        with pytest.raises(HTTPException) as exc:
            handler()
        assert exc.value.status_code == 501


def test_simple_mode_routes_code_and_theory_cleanly():
    code_simple = engine.answer("write binary search in python", simple_mode=True)
    assert code_simple.tool_used == "simplifier"
    assert "Simplified Beginner Version" in code_simple.completion

    theory_simple = engine.answer("what is ohm's law", simple_mode=True)
    assert theory_simple.tool_used == "theory_simple"

    req = GenerateRequest(prompt="write binary search in python", simple_mode=True)
    assert req.simple_mode is True
