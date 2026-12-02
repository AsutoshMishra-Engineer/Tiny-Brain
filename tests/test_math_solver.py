# Tests for symbolic mathematical reasoning engine (derivatives, integrals, equations, limits).
import pytest
from src.math_solver import (
    solve_differentiation,
    solve_equation,
    solve_integration,
    solve_limit,
    solve_math_question,
)
from src.inference import Engine

engine = Engine()


def test_differentiation_polynomial():
    ans = solve_differentiation("x^3 + 2x")
    assert ans is not None
    assert "3x^2 + 2" in ans
    assert "Power Rule" in ans or "Sum / Difference Rule" in ans
    assert "f'(x) =" in ans


def test_differentiation_product_trig():
    ans = solve_differentiation("sin(x)*cos(x)")
    assert ans is not None
    assert "Product Rule" in ans
    assert "cos(2x)" in ans or "cos(x)^2" in ans


def test_differentiation_custom_variable():
    ans = solve_differentiation("t^2 + 5t", var_raw="t")
    assert ans is not None
    assert "2t + 5" in ans
    assert "f'(t) =" in ans


def test_indefinite_integration():
    ans = solve_integration("x^2 + cos(x)")
    assert ans is not None
    assert "x^3/3 + sin(x)" in ans
    assert "+ C" in ans


def test_definite_integration():
    ans = solve_integration("3x^2", lower_raw="1", upper_raw="3")
    assert ans is not None
    assert "Integral = 26" in ans
    assert "Fundamental Theorem of Calculus" in ans


def test_linear_equation_solver():
    ans = solve_equation("2x + 5 = 15")
    assert ans is not None
    assert "Linear Equation" in ans
    assert "x = 5" in ans


def test_quadratic_equation_solver():
    ans = solve_equation("x^2 - 5x + 6 = 0")
    assert ans is not None
    assert "Quadratic Equation" in ans
    assert "Delta" in ans
    assert "x = 2" in ans and "x = 3" in ans


def test_roots_query():
    ans = solve_math_question("roots of x^2 - 16 = 0")
    assert ans is not None
    assert "x = -4" in ans and "x = 4" in ans


def test_limit_trig():
    ans = solve_limit("sin(x)/x", var_raw="x", to_raw="0")
    assert ans is not None
    assert "Limit = 1" in ans


def test_limit_removable_discontinuity():
    ans = solve_limit("(x^2 - 4)/(x - 2)", var_raw="x", to_raw="2")
    assert ans is not None
    assert "Limit = 4" in ans


def test_engine_integration_derivative():
    resp = engine.answer("derivative of x^2 + 4x")
    assert resp.source == "tool"
    assert resp.tool_used == "math"
    assert "2x + 4" in resp.completion


def test_engine_integration_equation():
    resp = engine.answer("solve 3x - 9 = 0")
    assert resp.source == "tool"
    assert resp.tool_used == "math"
    assert "x = 3" in resp.completion


def test_non_math_exclusion():
    assert solve_math_question("what is integration testing?") is None
    assert solve_math_question("explain the derivative market") is None
    assert solve_math_question("solve two sum in python") is None


# ---------------------------------------------------------------- input complexity guard (DoS protection)
import time

from src.math_solver import UNSAFE_MATH_MESSAGE, _is_safe_math_input


@pytest.mark.parametrize("expr", ["x^3 + 2x", "sin(x)*cos(x)", "x^2 - 5x + 6 = 0", "e^(2x)", "x**20",
                                  "(x+1)^2*(x-1)^3", "2^10 + 3^(x+1)", "12345678*x"])
def test_guard_allows_normal_expressions(expr):
    assert _is_safe_math_input(expr)


@pytest.mark.parametrize("expr", ["x^99999", "x**1000", "x^(100)", "x^ 21", "2^(9^9)", "10^20^20",
                                  "1234567890*x", "x + 123456789", "((((((((x))))))))", "x" * 161, "25!"])
def test_guard_rejects_dangerous_expressions(expr):
    assert not _is_safe_math_input(expr)


@pytest.mark.parametrize("query", [
    "derivative of x^99999",
    "integrate x**100000 dx",
    "integrate x^2 from 0 to 9999999999",
    "solve 1234567890x = 5",
    "limit of x^999 as x -> 0",
    "derivative of " + "(" * 8 + "x" + ")" * 8,
    "solve " + " + ".join(["x"] * 60) + " = 1",
    "derivative of 2^999999999",
])
def test_dangerous_math_is_blocked_quickly(query):
    t0 = time.perf_counter()
    ans = solve_math_question(query)
    elapsed_ms = (time.perf_counter() - t0) * 1000
    assert ans == UNSAFE_MATH_MESSAGE
    assert elapsed_ms < 50, f"guard took {elapsed_ms:.1f} ms"


def test_each_solver_guards_its_own_input():
    assert solve_differentiation("x^99999") == UNSAFE_MATH_MESSAGE
    assert solve_integration("x^2", lower_raw="0", upper_raw="10^30") == UNSAFE_MATH_MESSAGE
    assert solve_equation("x^5000 = 1") == UNSAFE_MATH_MESSAGE
    assert solve_limit("x^2", "x", "1234567890") == UNSAFE_MATH_MESSAGE


def test_normal_math_still_works_after_the_guard():
    assert "3x^2 + 2" in solve_math_question("derivative of x^3 + 2x")
    assert "8/3" in solve_math_question("integrate x^2 from 0 to 2")
    eq = solve_math_question("solve x^2 - 5x + 6 = 0")
    assert "x = 2" in eq and "x = 3" in eq
    assert "Limit = 1" in solve_math_question("limit of sin(x)/x as x -> 0")


def test_long_non_math_text_is_not_treated_as_math():
    long_question = "explain the difference between processes and threads " * 4
    assert solve_math_question(long_question) is None
