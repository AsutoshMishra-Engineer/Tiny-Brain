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
