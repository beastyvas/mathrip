"""Derive a picture for a step from its SymPy answer expression, and check the picture.

Visuals are pipeline-owned (never written by hand or by the model): verify.py calls
derive() for every gradable step and stores the result in step["visual"], then check()
confirms the picture ends on the verified answer. Kinds:

  numberLine     start + a chain of signed moves (integers)
  signs          a chain of x / ÷ factors and their signs (integer products)
  exprSteps      an expression reduced one operation at a time, next operation boxed
  fractionBars   two fractions and an operation
  percentBar     a percent of an amount, a fraction as a percent, or a percent off/up
  algebraSteps   an equation solved one move per line, or an expression distributed and
                 combined (built with SymPy in algebra_steps.py; every line is re-checked)
  polyArea       the box for a product of two sums, for factoring one (poly_steps.py), or
                 a square with a missing corner (quad_steps.py)
  graph          lines, points and a slope triangle / intercept / crossing (graphs.py),
                 or a curve (curves.py)
"""
from __future__ import annotations

import ast
import json
import re
from fractions import Fraction as F

import algebra_steps
import curves
import graphs
import poly_steps
import quad_steps

Num = F


class Unsupported(Exception):
    pass


# ---------- parsing a SymPy-syntax string into a small tree ----------

def _node(n: ast.AST):
    """Tree of ("num", Fraction) | ("bin", op, left, right) | ("neg", x)."""
    if isinstance(n, ast.Expression):
        return _node(n.body)
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
        return ("num", F(str(n.value)))
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
        inner = _node(n.operand)
        if inner[0] == "num":
            return ("num", -inner[1])
        return ("neg", inner)
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "Rational" and len(n.args) == 2:
        a, b = _node(n.args[0]), _node(n.args[1])
        if a[0] != "num" or b[0] != "num":
            raise Unsupported("Rational of non-numbers")
        return ("rat", a[1], b[1])
    if isinstance(n, ast.BinOp):
        ops = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Pow: "**"}
        op = ops.get(type(n.op))
        if not op:
            raise Unsupported(f"operator {type(n.op).__name__}")
        return ("bin", op, _node(n.left), _node(n.right))
    raise Unsupported(ast.dump(n)[:60])


def parse(expr: str):
    return _node(ast.parse(expr.strip(), mode="eval"))


def value(t) -> F:
    k = t[0]
    if k == "num":
        return t[1]
    if k == "rat":
        return t[1] / t[2]
    if k == "neg":
        return -value(t[1])
    op, a, b = t[1], value(t[2]), value(t[3])
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        return a / b
    if b.denominator != 1:
        raise Unsupported("fractional power")
    return a ** int(b)


def chain(t, ops: set[str]):
    """Flatten a left-leaning chain like a + b - c into [(None, a), ("+", b), ("-", c)]."""
    if t[0] == "bin" and t[1] in ops:
        return chain(t[2], ops) + [(t[1], t[3])]
    return [(None, t)]


def as_int(t) -> int:
    v = value(t)
    if t[0] not in ("num", "neg") or v.denominator != 1:
        raise Unsupported("not an integer literal")
    return int(v)


# ---------- LaTeX for exprSteps ----------

PREC = {"+": 1, "-": 1, "*": 2, "/": 2, "**": 3}
SYM = {"+": "+", "-": "-", "*": "\\times", "/": "\\div"}


def num_tex(v: F) -> str:
    if v.denominator == 1:
        return str(v.numerator)
    s = "-" if v < 0 else ""
    return f"{s}\\frac{{{abs(v.numerator)}}}{{{v.denominator}}}"


def tex(t, focus=None, parent_prec=0, right=False, after_op=False) -> str:
    if t is focus:
        inner = tex(t, None, 0)
        return f"\\boxed{{{inner}}}"
    k = t[0]
    if k == "num":
        s = num_tex(t[1])
        return f"({s})" if t[1] < 0 and after_op else s
    if k == "rat":
        return num_tex(t[1] / t[2])
    if k == "neg":
        return f"-{tex(t[1], focus, 3)}"
    op = t[1]
    p = PREC[op]
    if op == "**":
        base = tex(t[2], focus, 4, after_op=True)
        if t[2][0] == "num" and t[2][1] < 0:
            base = f"({num_tex(t[2][1])})"
        s = f"{base}^{{{tex(t[3], focus, 0)}}}"
    else:
        s = f"{tex(t[2], focus, p, after_op=after_op)} {SYM[op]} {tex(t[3], focus, p, right=True, after_op=True)}"
    # Keep the tree's grouping: lower precedence needs parentheses, and so does a right
    # operand at the same level (a - (b + c), a / (b * c)).
    need = p < parent_prec or (right and p == parent_prec)
    return f"\\left({s}\\right)" if need else s


def reduce_steps(t) -> list[str]:
    """Post-order evaluation: each state with the next operation boxed, then the result."""
    steps = []
    tree = t
    while tree[0] == "bin":
        node = _first_ready(tree)
        steps.append(tex(tree, focus=node))
        tree = _replace(tree, node, ("num", value(node)))
    steps.append(num_tex(value(tree)))
    return steps


def _first_ready(t):
    """Leftmost operation whose operands are both plain numbers, in post-order."""
    if t[0] != "bin":
        return None
    for child in (t[2], t[3]):
        found = _first_ready(child)
        if found is not None:
            return found
    return t


def _replace(t, target, new):
    if t is target:
        return new
    if t[0] == "bin":
        return ("bin", t[1], _replace(t[2], target, new), _replace(t[3], target, new))
    if t[0] == "neg":
        return ("neg", _replace(t[1], target, new))
    return t


# ---------- derive ----------

def _int_chain(t, ops):
    items = chain(t, ops)
    return [(op, as_int(x)) for op, x in items]


# Equation steps whose unknown isn't called x in the problem (the equation solves for b).
NOT_X = {"point-slope-form", "parallel-perpendicular"}
REWRITE = {"combine-like-terms", "distributive-property", "simplify-expressions", "add-subtract-polynomials"}
REL_RE = re.compile(r"\$[^$]*?(\\le|\\ge|<|>)[^$]*\$")


def _algebra(step: dict, skill_id: str) -> dict | None:
    try:
        if step.get("type") == "expressionInput" and skill_id in REWRITE:
            lines = algebra_steps.rewrite_lines(step["answer"]["sympy"] or step["answer"]["value"])
        elif step.get("type") == "numericInput" and skill_id not in NOT_X:
            params = json.loads((step.get("widget") or {}).get("params") or "{}")
            if "equation" not in params or params.get("variable", "x") != "x":
                return None
            rel = "="
            if skill_id == "solve-linear-inequalities":
                m = REL_RE.search(step["prompt"])
                rel = m.group(1) if m else "="
            lines = algebra_steps.solve_lines(params["equation"], rel)
        else:
            return None
    except (algebra_steps.NoSteps, SyntaxError, TypeError, ValueError):
        return None
    return {"kind": "algebraSteps", "params": {"lines": lines}}


def derive(step: dict, skill_id: str) -> dict | None:
    """A visual for this step, or None when nothing fits."""
    if curves.spec(step):
        return curves.derive(step)
    if skill_id in quad_steps.SKILLS:
        return quad_steps.derive(step, skill_id)
    if skill_id in poly_steps.SKILLS:
        return poly_steps.derive(step, skill_id)
    g = graphs.derive(step, skill_id)
    if g:
        return g
    alg = _algebra(step, skill_id)
    if alg:
        return alg
    expr = (step.get("answer") or {}).get("sympy")
    if step.get("type") != "numericInput" or not expr:
        return None
    try:
        t = parse(expr)
        if skill_id == "integers-add-subtract":
            items = _int_chain(t, {"+", "-"})
            if len(items) < 2:
                return None
            moves = [{"op": op, "value": v, "delta": v if op == "+" else -v} for op, v in items[1:]]
            return {"kind": "numberLine", "params": {"start": items[0][1], "moves": moves}}
        if skill_id == "integers-multiply-divide":
            items = _int_chain(t, {"*", "/"})
            if len(items) < 2:
                return None
            return {"kind": "signs", "params": {"terms": [{"op": op, "value": v} for op, v in items]}}
        if skill_id in ("order-of-operations", "evaluate-expressions"):
            steps = reduce_steps(t)
            return {"kind": "exprSteps", "params": {"steps": steps}} if len(steps) > 2 else None
        if skill_id == "fractions-operations":
            if t[0] == "bin" and t[1] in "+-*/" and t[2][0] == "rat" and t[3][0] == "rat":
                a, b = t[2], t[3]
                return {"kind": "fractionBars", "params": {
                    "a": [int(a[1]), int(a[2])], "b": [int(b[1]), int(b[2])], "op": t[1]}}
            return None
        if skill_id == "decimals-percents":
            return _percent(t)
    except (Unsupported, ZeroDivisionError, SyntaxError, ValueError):
        return None
    return None


def _percent(t) -> dict | None:
    def pct_of(r):
        return int(r[1]) if r[0] == "rat" and r[2] == 100 and r[1].denominator == 1 else None

    if t[0] == "rat" and t[2] == 100:
        return {"kind": "percentBar", "params": {"mode": "of", "pct": int(t[1]), "base": 1}}
    if t[0] == "bin" and t[1] == "*":
        left, right = t[2], t[3]
        if pct_of(left) is not None and right[0] == "num":
            return {"kind": "percentBar", "params": {"mode": "of", "pct": pct_of(left), "base": int(right[1])}}
        if left[0] == "rat" and left[2] != 100 and right == ("num", F(100)):
            return {"kind": "percentBar", "params": {"mode": "toPercent", "n": int(left[1]), "d": int(left[2])}}
        if left[0] == "num" and right[0] == "bin" and right[1] in "+-" and right[2] == ("num", F(1)) and pct_of(right[3]) is not None:
            mode = "off" if right[1] == "-" else "up"
            return {"kind": "percentBar", "params": {"mode": mode, "pct": pct_of(right[3]), "base": int(left[1])}}
    return None


# ---------- check ----------

def result(visual: dict) -> F:
    k, p = visual["kind"], visual["params"]
    if k == "numberLine":
        if any(m["delta"] != (m["value"] if m["op"] == "+" else -m["value"]) for m in p["moves"]):
            raise ValueError("move delta doesn't match its op and value")
        return F(p["start"] + sum(m["delta"] for m in p["moves"]))
    if k == "signs":
        acc = F(p["terms"][0]["value"])
        for term in p["terms"][1:]:
            acc = acc * term["value"] if term["op"] == "*" else acc / term["value"]
        return acc
    if k == "exprSteps":
        return value(parse(p["steps"][-1].replace("\\frac{", "Rational(").replace("}{", ",").replace("}", ")")))
    if k == "fractionBars":
        a, b = F(*p["a"]), F(*p["b"])
        return {"+": a + b, "-": a - b, "*": a * b, "/": a / b}[p["op"]]
    if k == "percentBar":
        m = p["mode"]
        if m == "of":
            return F(p["pct"], 100) * p["base"]
        if m == "toPercent":
            return F(p["n"], p["d"]) * 100
        if m == "off":
            return p["base"] * (1 - F(p["pct"], 100))
        if m == "up":
            return p["base"] * (1 + F(p["pct"], 100))
    raise ValueError(f"unknown visual kind {k}")


def check(step: dict) -> list[str]:
    """Errors if the step's visual doesn't land on its answer."""
    visual = step.get("visual")
    if not visual:
        return []
    if visual["kind"] == "graph":
        return curves.check(step) if visual["params"].get("curves") else graphs.check(step)
    if visual["kind"] == "polyArea" and visual["params"]["mode"] == "complete":
        return [f"{step['id']}: {e}" for e in quad_steps.check_square(visual, step["answer"]["value"])]
    if visual["kind"] == "polyArea":
        return [f"{step['id']}: {e}" for e in poly_steps.check_area(visual, step["answer"]["value"])]
    if visual["kind"] == "algebraSteps":
        return [f"{step['id']}: {e}" for e in algebra_steps.check_lines(visual["params"]["lines"], step["answer"]["value"])]
    try:
        got = result(visual)
        want = F(step["answer"]["value"].strip())
    except (ValueError, KeyError, ZeroDivisionError, Unsupported, SyntaxError) as exc:
        return [f"{step['id']}: visual can't be checked ({exc})"]
    if got != want:
        return [f"{step['id']}: visual ends at {got}, answer is {want}"]
    return []
