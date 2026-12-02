# Tiny Brains Mathematical Reasoning and Symbolic Solver.
# Evaluates derivatives, integrals, equations, and limits with step-by-step reasoning.
import re
from typing import Optional

sp = None
parse_expr = None
_TRANS = None
_SYMPY_AVAILABLE: Optional[bool] = None


def _ensure_sympy() -> bool:
    """Lazy-load SymPy only when symbolic calculus or equation solving is actually requested."""
    global sp, parse_expr, _TRANS, _SYMPY_AVAILABLE
    if _SYMPY_AVAILABLE is not None:
        return _SYMPY_AVAILABLE
    try:
        import sympy as _sp
        from sympy.parsing.sympy_parser import (
            convert_xor,
            implicit_multiplication_application,
            parse_expr as _parse_expr,
            standard_transformations,
        )
        sp = _sp
        parse_expr = _parse_expr
        _TRANS = standard_transformations + (implicit_multiplication_application, convert_xor)
        _SYMPY_AVAILABLE = True
    except ImportError:
        _SYMPY_AVAILABLE = False
    return _SYMPY_AVAILABLE


# ---------------------------------------------------------------- input complexity guard
# SymPy evaluates integer powers and factorials eagerly, so "2^999999" or "10^20^20" can freeze the
# CPU. Every solver checks its raw input with _is_safe_math_input() before calling parse_expr().
MAX_MATH_INPUT_CHARS = 160
MAX_EXPONENT = 20
MAX_INTEGER_DIGITS = 8
MAX_NESTING_DEPTH = 6
UNSAFE_MATH_MESSAGE = (
    "That expression is too large for me to solve safely. Please keep it under "
    f"{MAX_MATH_INPUT_CHARS} characters, with exponents up to {MAX_EXPONENT}, numbers up to "
    f"{MAX_INTEGER_DIGITS} digits, and at most {MAX_NESTING_DEPTH} levels of brackets."
)
_POWER_OP = re.compile(r"\^|\*\*")


def _exponent_operand(s: str, start: int):
    """(exponent text, index after it) for the exponent written right after a power operator."""
    i = start
    while i < len(s) and s[i] == " ":
        i += 1
    if i < len(s) and s[i] in "([{":
        depth = 0
        for j in range(i, len(s)):
            if s[j] in "([{":
                depth += 1
            elif s[j] in ")]}":
                depth -= 1
                if depth == 0:
                    return s[i:j + 1], j + 1
        return s[i:], len(s)
    m = re.match(r"[+-]?[\w.]*", s[i:])
    return m.group(0), i + m.end()


def _is_safe_math_input(expr_str: Optional[str]) -> bool:
    """False for inputs that could make SymPy run for a very long time. Pure string checks, no SymPy."""
    if expr_str is None:
        return True
    s = str(expr_str)
    if len(s) > MAX_MATH_INPUT_CHARS:
        return False
    if any(ch in s for ch in ("_", "'", '"', ";", "\\", "[", "]", "{", "}")):
        return False
    if re.search(r"\d{%d,}" % (MAX_INTEGER_DIGITS + 1), s):
        return False
    depth = 0
    for ch in s:
        if ch in "([{":
            depth += 1
            if depth > MAX_NESTING_DEPTH:
                return False
        elif ch in ")]}":
            depth = max(0, depth - 1)
    for m in _POWER_OP.finditer(s):
        exponent, end = _exponent_operand(s, m.end())
        if _POWER_OP.search(exponent):
            return False  # a power inside an exponent: 2^(9^9)
        if any(int(n) > MAX_EXPONENT for n in re.findall(r"\d+", exponent)):
            return False
        if _POWER_OP.match(s[end:].lstrip(" ")):
            return False  # chained power without brackets: "10^20^20" is 10^(20^20)
    for m in re.finditer(r"(\d+)\s*!", s):  # factorials are evaluated eagerly too
        if int(m.group(1)) > MAX_EXPONENT:
            return False
    return True


def _clean_str(expr) -> str:
    """Format sympy expression to clean readable mathematical string."""
    s = str(expr).replace("**", "^")
    # Clean up 2*x to 2x for simple variable multiples where appropriate
    s = re.sub(r"(\d+)\*([a-zA-Z])", r"\1\2", s)
    return s


def solve_differentiation(expr_raw: str, var_raw: Optional[str] = None) -> Optional[str]:
    """Computes derivative of an expression with step-by-step reasoning."""
    if not (_is_safe_math_input(expr_raw) and _is_safe_math_input(var_raw)):
        return UNSAFE_MATH_MESSAGE
    if not _ensure_sympy():
        return None
    try:
        expr_clean = expr_raw.strip().rstrip("?")
        expr_clean = re.sub(r"\s+with\s+respect\s+to\s+[a-zA-Z]$", "", expr_clean, flags=re.I).strip()
        expr = parse_expr(expr_clean, transformations=_TRANS)
        
        # Determine variable of differentiation
        symbols = list(expr.free_symbols)
        if var_raw:
            var = sp.Symbol(var_raw.strip())
        elif symbols:
            # Default to 'x' if present, otherwise first symbol
            var = sp.Symbol("x") if sp.Symbol("x") in symbols else symbols[0]
        else:
            var = sp.Symbol("x")
            
        result = sp.diff(expr, var)
        result_simplified = sp.simplify(result)
        
        orig_str = _clean_str(expr)
        res_str = _clean_str(result_simplified)
        var_str = str(var)
        
        # Identify rules used
        rules = []
        if expr.is_Add:
            rules.append("Sum / Difference Rule: d/d" + var_str + "[u + v] = du/d" + var_str + " + dv/d" + var_str)
        if expr.is_Mul:
            rules.append("Product Rule: d/d" + var_str + "[u * v] = u * dv/d" + var_str + " + v * du/d" + var_str)
        if expr.is_Pow:
            rules.append("Power Rule: d/d" + var_str + "[x^n] = n * x^(n - 1)")
        if any(f.func in (sp.sin, sp.cos, sp.tan, sp.exp, sp.log) for f in expr.atoms(sp.Function)):
            rules.append("Standard Transcendental / Trigonometric Derivative Rules")
            
        rule_desc = "\n".join(f"- {r}" for r in rules) if rules else "- Standard differentiation rules"

        lines = [
            f"### Mathematical Reasoning: Differentiation",
            f"**Function**: f({var_str}) = {orig_str}",
            f"**Target**: Find the derivative with respect to {var_str} (d/d{var_str})",
            "",
            "#### Step-by-Step Walkthrough:",
            f"1. **Identify the Function**:",
            f"   f({var_str}) = {orig_str}",
            f"2. **Applicable Differentiation Rules**:",
            rule_desc,
            f"3. **Compute Derivative Term-by-Term**:",
            f"   d/d{var_str} [{orig_str}] = {_clean_str(result)}",
        ]
        if str(result) != str(result_simplified):
            lines.append(f"4. **Simplify Result**:\n   f'({var_str}) = {res_str}")
        lines.extend([
            "",
            f"**Final Result**:",
            f"f'({var_str}) = {res_str}"
        ])
        return "\n".join(lines)
    except Exception:
        return None


def solve_integration(expr_raw: str, var_raw: Optional[str] = None, lower_raw: Optional[str] = None, upper_raw: Optional[str] = None) -> Optional[str]:
    """Computes indefinite or definite integral with step-by-step reasoning."""
    if not all(_is_safe_math_input(x) for x in (expr_raw, var_raw, lower_raw, upper_raw)):
        return UNSAFE_MATH_MESSAGE
    if not _ensure_sympy():
        return None
    try:
        expr_clean = expr_raw.strip().rstrip("?")
        expr_clean = re.sub(r"\s*d[a-zA-Z]$", "", expr_clean).strip()
        expr = parse_expr(expr_clean, transformations=_TRANS)
        
        symbols = list(expr.free_symbols)
        if var_raw:
            var = sp.Symbol(var_raw.strip())
        elif symbols:
            var = sp.Symbol("x") if sp.Symbol("x") in symbols else symbols[0]
        else:
            var = sp.Symbol("x")
            
        var_str = str(var)
        orig_str = _clean_str(expr)
        
        # Definite integral
        if lower_raw is not None and upper_raw is not None:
            a = parse_expr(lower_raw.strip(), transformations=_TRANS)
            b = parse_expr(upper_raw.strip(), transformations=_TRANS)
            antideriv = sp.integrate(expr, var)
            val = sp.integrate(expr, (var, a, b))
            val_simp = sp.simplify(val)
            
            lines = [
                f"### Mathematical Reasoning: Definite Integration",
                f"**Problem**: Evaluate definite integral from {_clean_str(a)} to {_clean_str(b)} of ({orig_str}) d{var_str}",
                "",
                "#### Step-by-Step Walkthrough:",
                f"1. **Find the Antiderivative F({var_str})**:",
                f"   F({var_str}) = {_clean_str(antideriv)}",
                f"2. **Apply the Fundamental Theorem of Calculus (F(b) - F(a))**:",
                f"   F({_clean_str(b)}) = {_clean_str(antideriv.subs(var, b))}",
                f"   F({_clean_str(a)}) = {_clean_str(antideriv.subs(var, a))}",
                f"3. **Compute the Difference**:",
                f"   [{_clean_str(antideriv)}]_{_clean_str(a)}^{_clean_str(b)} = {_clean_str(val_simp)}",
                "",
                f"**Final Result**:",
                f"Integral = {_clean_str(val_simp)}"
            ]
            return "\n".join(lines)
            
        # Indefinite integral
        antideriv = sp.integrate(expr, var)
        antideriv_simp = sp.simplify(antideriv)
        anti_str = _clean_str(antideriv_simp)
        
        lines = [
            f"### Mathematical Reasoning: Indefinite Integration",
            f"**Problem**: Find the indefinite integral of ({orig_str}) d{var_str}",
            "",
            "#### Step-by-Step Walkthrough:",
            f"1. **Identify the Integrand**:",
            f"   Integral of ({orig_str}) with respect to {var_str}",
            f"2. **Integrate Term-by-Term**:",
            f"   Applying standard integration rules (Power rule integral x^n dx = x^(n + 1)/(n + 1), trigonometric integrals):",
            f"   Antiderivative = {anti_str}",
            f"3. **Add Constant of Integration (+ C)**:",
            f"   Indefinite integrals always include an arbitrary integration constant C.",
            "",
            f"**Final Result**:",
            f"{anti_str} + C"
        ]
        return "\n".join(lines)
    except Exception:
        return None


def solve_equation(eq_raw: str, var_raw: Optional[str] = None) -> Optional[str]:
    """Solves algebraic equations (linear, quadratic, polynomial) with step-by-step reasoning."""
    if not (_is_safe_math_input(eq_raw) and _is_safe_math_input(var_raw)):
        return UNSAFE_MATH_MESSAGE
    if not _ensure_sympy():
        return None
    try:
        s = eq_raw.strip().rstrip("?")
        if "=" in s:
            lhs_str, rhs_str = s.split("=", 1)
        else:
            lhs_str, rhs_str = s, "0"
            
        lhs = parse_expr(lhs_str.strip(), transformations=_TRANS)
        rhs = parse_expr(rhs_str.strip(), transformations=_TRANS)
        diff_expr = sp.simplify(lhs - rhs)
        
        symbols = list(diff_expr.free_symbols)
        if not symbols:
            return None
            
        if var_raw:
            var = sp.Symbol(var_raw.strip())
        else:
            var = sp.Symbol("x") if sp.Symbol("x") in symbols else symbols[0]
            
        var_str = str(var)
        sols = sp.solve(diff_expr, var)
        
        # Check polynomial properties
        try:
            poly = sp.Poly(diff_expr, var)
            deg = poly.degree()
            coeffs = poly.all_coeffs()
        except Exception:
            deg = None
            coeffs = []
            
        lines = [
            f"### Mathematical Reasoning: Equation Solving",
            f"**Equation**: {_clean_str(lhs)} = {_clean_str(rhs)}",
            f"**Standard Form**: {_clean_str(diff_expr)} = 0",
            "",
            "#### Step-by-Step Walkthrough:",
        ]
        
        if deg == 1:
            # Linear equation: a*x + b = 0 => x = -b/a
            a, b = coeffs[0], coeffs[1] if len(coeffs) > 1 else 0
            lines.extend([
                f"1. **Equation Type**: Linear Equation (Degree 1)",
                f"2. **Isolate the Variable Term**:",
                f"   {_clean_str(a)}*{var_str} = {_clean_str(-b)}",
                f"3. **Divide by Coefficient ({_clean_str(a)})**:",
                f"   {var_str} = {_clean_str(-b / a)}",
            ])
        elif deg == 2:
            # Quadratic equation: a*x^2 + b*x + c = 0
            a = coeffs[0]
            b = coeffs[1] if len(coeffs) > 1 else 0
            c = coeffs[2] if len(coeffs) > 2 else 0
            discriminant = sp.simplify(b**2 - 4 * a * c)
            lines.extend([
                f"1. **Equation Type**: Quadratic Equation (Degree 2)",
                f"   Coefficients: a = {_clean_str(a)}, b = {_clean_str(b)}, c = {_clean_str(c)}",
                f"2. **Compute the Discriminant (Delta = b^2 - 4ac)**:",
                f"   Delta = ({_clean_str(b)})^2 - 4 * ({_clean_str(a)}) * ({_clean_str(c)}) = {_clean_str(discriminant)}",
            ])
            if discriminant > 0:
                lines.append(f"   Since Delta > 0, the equation has two distinct real roots.")
            elif discriminant == 0:
                lines.append(f"   Since Delta = 0, the equation has one repeated real root.")
            else:
                lines.append(f"   Since Delta < 0, the equation has two complex conjugate roots.")
            lines.extend([
                f"3. **Apply the Quadratic Formula**:",
                f"   {var_str} = (-b +/- sqrt(Delta)) / (2a)",
                f"   {var_str} = (-({_clean_str(b)}) +/- sqrt({_clean_str(discriminant)})) / (2 * {_clean_str(a)})",
            ])
        else:
            lines.extend([
                f"1. **Analyze Expression**: Degree {deg if deg is not None else 'general'} polynomial or algebraic relation.",
                f"2. **Find Roots by Factoring / Symbolic Solver**:",
                f"   Roots satisfy {_clean_str(diff_expr)} = 0",
            ])
            
        sols_str = ", ".join(f"{var_str} = {_clean_str(s)}" for s in sols)
        lines.extend([
            "",
            f"**Final Result**:",
            sols_str if sols else f"No algebraic solutions found."
        ])
        return "\n".join(lines)
    except Exception:
        return None


def solve_limit(expr_raw: str, var_raw: str, to_raw: str) -> Optional[str]:
    """Computes limit with step-by-step reasoning."""
    if not all(_is_safe_math_input(x) for x in (expr_raw, var_raw, to_raw)):
        return UNSAFE_MATH_MESSAGE
    if not _ensure_sympy():
        return None
    try:
        expr = parse_expr(expr_raw.strip(), transformations=_TRANS)
        var = sp.Symbol(var_raw.strip())
        
        to_clean = to_raw.strip()
        if to_clean in ("inf", "infinity", "+inf"):
            pt = sp.oo
        elif to_clean in ("-inf", "-infinity"):
            pt = -sp.oo
        elif to_clean == "pi":
            pt = sp.pi
        else:
            pt = parse_expr(to_clean, transformations=_TRANS)
            
        lim_val = sp.limit(expr, var, pt)
        lim_val_simp = sp.simplify(lim_val)
        
        var_str = str(var)
        pt_str = _clean_str(pt)
        orig_str = _clean_str(expr)
        
        lines = [
            f"### Mathematical Reasoning: Limit Evaluation",
            f"**Problem**: Evaluate limit of ({orig_str}) as {var_str} -> {pt_str}",
            "",
            "#### Step-by-Step Walkthrough:",
            f"1. **Identify the Function and Target Point**:",
            f"   f({var_str}) = {orig_str}",
            f"   Target: {var_str} -> {pt_str}",
            f"2. **Direct Substitution Analysis**:",
        ]
        
        try:
            direct_val = expr.subs(var, pt)
            if direct_val.is_finite:
                lines.append(f"   Direct substitution yields: f({pt_str}) = {_clean_str(direct_val)} (continuous at this point).")
            else:
                lines.append(f"   Direct substitution yields an indeterminate or unbounded form, requiring algebraic simplification or L'Hopital's rule.")
        except Exception:
            lines.append(f"   Direct substitution produces an indeterminate form (e.g. 0/0 or inf/inf), requiring algebraic reduction or L'Hopital's rule.")
            
        lines.extend([
            f"3. **Compute the Limit**:",
            f"   lim ({var_str} -> {pt_str}) [{orig_str}] = {_clean_str(lim_val_simp)}",
            "",
            f"**Final Result**:",
            f"Limit = {_clean_str(lim_val_simp)}"
        ])
        return "\n".join(lines)
    except Exception:
        return None


def solve_math_question(query: str) -> Optional[str]:
    """Main routing function for mathematical reasoning queries.
    
    Recognizes derivatives, integrals, algebraic equations, and limits.
    Returns None for non-mathematical queries or when parsing fails.
    """
    if not query:
        return None
        
    q = query.strip()
    
    # Exclude purely conversational or definitional questions
    if re.match(r"^(?:what\s+is|define|explain|tell\s+me\s+about|why\s+is|difference\s+between)\b", q, re.I):
        return None
        
    # Exclude questions about programming or coding
    if re.search(r"\b(?:python|javascript|cpp|c\+\+|code|function|class|method|algo|algorithm)\b", q, re.I):
        return None
        
    # Oversized math commands are refused before any routing reaches SymPy.
    if len(q) > MAX_MATH_INPUT_CHARS and re.match(
            r"^(?:find\s+(?:the\s+)?)?(?:integral|integrate|integrating|integration|derivative|differentiate|"
            r"differentiation|diff|d/d[a-zA-Z]|limit|solve|roots?\s+of)\b", q, re.I):
        return UNSAFE_MATH_MESSAGE

    # 1. Definite Integration: "integrate x^2 from 0 to 2" or "integral of 3x^2 dx from 1 to 3"
    m_def_int = re.search(r"(?:integral|integrate|integrating|integration)\s+(?:of\s+)?(.+?)\s+from\s+(.+?)\s+to\s+(.+)$", q, re.I)
    if m_def_int:
        expr_raw, a_raw, b_raw = m_def_int.groups()
        return solve_integration(expr_raw, lower_raw=a_raw, upper_raw=b_raw)
        
    # 2. Indefinite Integration: "integrate x^2 + cos(x) dx" or "integral of e^(2x)"
    m_indef_int = re.search(r"^(?:find\s+(?:the\s+)?)?(?:integral|integrate|integrating|integration)\s+(?:of\s+)?(.+)$", q, re.I)
    if m_indef_int:
        return solve_integration(m_indef_int.group(1))
        
    # 3. Differentiation: "derivative of x^3 + 2x" or "d/dx(sin(x))" or "differentiate x*ln(x)"
    m_diff_1 = re.search(r"^(?:find\s+(?:the\s+)?)?(?:derivative|differentiate|differentiation|diff)\s+(?:of\s+)?(.+?)(?:\s+with\s+respect\s+to\s+([a-zA-Z]))?$", q, re.I)
    if m_diff_1:
        return solve_differentiation(m_diff_1.group(1), m_diff_1.group(2))
        
    m_diff_2 = re.search(r"^d/d([a-zA-Z])\s*\(?(.+?)\)?$", q, re.I)
    if m_diff_2:
        return solve_differentiation(m_diff_2.group(2), m_diff_2.group(1))
        
    # 4. Limit: "limit of sin(x)/x as x -> 0"
    m_lim = re.search(r"^(?:find\s+(?:the\s+)?)?limit\s+of\s+(.+?)\s+as\s+([a-zA-Z])\s*(?:->|to)\s*(.+)$", q, re.I)
    if m_lim:
        return solve_limit(m_lim.group(1), m_lim.group(2), m_lim.group(3))
        
    # 5. Equation solving: "solve 2x + 5 = 15" or "solve x^2 - 5x + 6 = 0" or "roots of x^2 - 4 = 0"
    m_eq = re.search(r"^(?:find\s+(?:the\s+)?)?solve\s+(?:the\s+equation\s+)?(.+?=.+)$", q, re.I)
    if m_eq:
        return solve_equation(m_eq.group(1))
        
    m_roots = re.search(r"^(?:find\s+(?:the\s+)?)?roots?\s+of\s+(.+?)(?:=\s*0)?$", q, re.I)
    if m_roots:
        return solve_equation(m_roots.group(1))
        
    return None
