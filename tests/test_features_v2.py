# Tests for Multi-Code Backup, Simplification, Greetings, and Auth Endpoints
import pytest
from pydantic import ValidationError
from deploy.app import auth_signup, auth_signin, AuthSignupRequest, AuthSigninRequest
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
    # Valid 6 character password accepted
    signup_req = AuthSignupRequest(email="testuser@example.com", password="pass12", name="Asutosh")
    signup_res = auth_signup(signup_req)
    assert signup_res["user"]["name"] == "Asutosh"
    assert signup_res["user"]["email"] == "testuser@example.com"
    assert "token" in signup_res

    # Signin with 6 character password
    signin_req = AuthSigninRequest(email="testuser@example.com", password="pass12")
    signin_res = auth_signin(signin_req)
    assert "token" in signin_res

    # Password shorter than 6 characters raises ValidationError
    with pytest.raises(ValidationError):
        AuthSignupRequest(email="bad@example.com", password="12345", name="Bad")
