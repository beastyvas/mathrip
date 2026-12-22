"""Worked steps for the function and quadratic skills, derived with SymPy.

  inverse_lines   y = 3x + 2 -> swap -> peel the operations off y
  root_lines      2(x - 3)^2 - 5 = 13 -> take square roots
  complete_lines  x^2 + 6x + 5 -> (x + 3)^2 - 4
  complete_solve  x^2 + 6x + 2 = 0, solved by completing the square
  formula_lines   the quadratic formula, filled in
  expand_lines    2(x - 3)^2 + 1 -> 2x^2 - 12x + 19
  square_box      the box picture with its missing corner

Lines carry "expr", "solves" or "forward" so algebra_steps.check_lines can re-check them.
"""
from __future__ import annotations

import ast
import re

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr

import algebra_steps
from algebra_steps import NoSteps, tex
from poly_steps import SOLVE_RE

x, y = sp.symbols("x y")
OR = " \\quad\\text{or}\\quad "


def root(sides: str, which: int) -> str:
    """ "x**2 - 6*x + 4, 0" -> "solve(Eq(x**2 - 6*x + 4, 0), x)[i]" for the smaller (0) or larger (1) root.

    SymPy doesn't sort roots like 3 - sqrt(5), so look up where it put the one we want.
    """
    lhs, rhs = sides.rsplit(", ", 1)
    rs = [float(r) for r in sp.solve(parse_expr(lhs) - parse_expr(rhs), x)]
    return f"solve(Eq({lhs}, {rhs}), x)[{rs.index(sorted(rs)[which])}]"


def signed(v) -> str:
    v = sp.sympify(v)
    return f"- {tex(-v)}" if v.could_extract_minus_sign() else f"+ {tex(v)}"


def par(v) -> str:
    v = sp.sympify(v)
    return f"({tex(v)})" if v.could_extract_minus_sign() else tex(v)


def abc(e: sp.Expr) -> tuple:
    p = sp.Poly(sp.expand(e), x)
    if p.degree() != 2:
        raise NoSteps("not a quadratic")
    return tuple(p.coeff_monomial(x**k) for k in (2, 1, 0))


def roots_line(e: sp.Expr, note: str) -> dict:
    rs = sorted({sp.nsimplify(sp.expand(r)) for r in sp.solve(e, x)}, key=lambda r: -float(r))
    return {"tex": OR.join(f"x = {tex(r) if r.is_rational else surd_tex(r)}" for r in rs), "note": note, "solves": [str(x - r) for r in rs]}


def surd_tex(r) -> str:
    """h +- s over one bottom, with the plain number first: (-3 + sqrt(5))/2."""
    r = sp.expand(r)
    h = r.as_coeff_Add()[0]
    bottom = sp.ilcm(1, 1, *[sp.fraction(p)[1] for p in sp.Add.make_args(r)])
    h, s = sp.expand(h * bottom), sp.expand((r - h) * bottom)
    top = tex(s) if h == 0 else f"{tex(h)} {signed(s)}"
    return top if bottom == 1 else f"\\frac{{{top}}}{{{bottom}}}"


def _split(src: str) -> tuple[str, str]:
    m = SOLVE_RE.match(src.strip())
    if not m:
        raise NoSteps("not a solve(...)[i]")
    return (m["l"], m["r"]) if m["l"] else (m["e"], "0")


def _pick(e, answer: str) -> str:
    rs = [float(r) for r in sp.solve(e, x)]
    if len(rs) < 2:
        return ""
    return f" The question asks for the {'larger' if float(parse_expr(answer)) == max(rs) else 'smaller'} one."


def root_lines(src: str, answer: str) -> list[dict]:
    ls, rs = _split(src)
    L, R = parse_expr(ls), parse_expr(rs)
    e = sp.expand(L - R)
    a, b, c = abc(e)
    h = b / (2 * a)
    v = sp.nsimplify(h**2 - c / a)
    if v <= 0:
        raise NoSteps("no two real roots")
    inside = tex(x + h)
    sq = f"({inside})^2" if h else "x^2"
    A = "" if a == 1 else tex(a)
    out = [{"tex": f"{tex(parse_expr(ls, evaluate=False))} = {tex(R)}", "note": "Start with the equation.", "solves": [str(L - R)]}]

    def add(t, note, *eqs):
        if t != out[-1]["tex"].replace("\\left", "").replace("\\right", "").replace("^{2}", "^2"):
            out.append({"tex": t, "note": note, "solves": [str(q) for q in eqs]})

    k = sp.nsimplify(sp.expand(L - a * (x + h) ** 2))
    if k:
        add(f"{A}{sq} = {tex(a * v)}", f"{'Subtract' if k > 0 else 'Add'} ${tex(abs(k))}$ {'from' if k > 0 else 'to'} both sides to get the square on its own.", e)
    if a != 1:
        add(f"{sq} = {tex(v)}", f"Divide both sides by ${tex(a)}$.", e)
    s = sp.sqrt(v)
    if h:
        add(f"{inside} = {tex(s)}{OR}{inside} = -{tex(s)}", f"Take the square root of both sides. Two numbers square to ${tex(v)}$: a positive and a negative.", x + h - s, x + h + s)
        note = "Solve each little equation."
    else:
        note = f"Take the square root of both sides. Two numbers square to ${tex(v)}$: a positive and a negative."
    last = roots_line(e, note + _pick(e, answer))
    return [*out, last]


def complete_lines(src: str) -> list[dict]:
    e = sp.expand(parse_expr(src))
    a, b, c = abc(e)
    h, k = b / (2 * a), c - b**2 / (4 * a)
    if b == 0 or not h.is_integer:
        raise NoSteps("half the middle isn't whole")
    out = [{"tex": tex(e), "note": "Start here." if a == 1 else f"Pull the ${tex(a)}$ out of the $x$ terms first.", "expr": src}]
    if a == 1:
        out.append({"tex": f"x^2 {signed(b * x)} + {tex(h**2)} - {tex(h**2)}" + (f" {signed(c)}" if c else ""),
                    "note": f"Half of ${tex(b)}$ is ${tex(h)}$, and ${par(h)}^2 = {tex(h**2)}$. Add it and take it away again, so nothing changes.", "expr": src})
        note = f"The first three terms are the perfect square $({tex(x + h)})^2$. Combine the leftover numbers."
    else:
        out.append({"tex": f"{tex(a)}(x^2 {signed(b / a * x)})" + (f" {signed(c)}" if c else ""), "note": f"Now complete the square inside. Half of ${tex(b / a)}$ is ${tex(h)}$, squared is ${tex(h**2)}$.", "expr": src})
        out.append({"tex": f"{tex(a)}(x^2 {signed(b / a * x)} + {tex(h**2)}) - {tex(a)} \\cdot {tex(h**2)}" + (f" {signed(c)}" if c else ""),
                    "note": f"Adding ${tex(h**2)}$ inside really adds ${tex(a)} \\cdot {tex(h**2)}$, so take that away outside.", "expr": src})
        note = "Write the bracket as a square and combine the leftover numbers."
    out.append({"tex": f"{'' if a == 1 else tex(a)}({tex(x + h)})^2" + (f" {signed(k)}" if k else ""), "note": note, "expr": src})
    return out


def complete_solve(src: str, answer: str) -> list[dict]:
    ls, rs = _split(src)
    L, R = parse_expr(ls), parse_expr(rs)
    e = sp.expand(L - R)
    a, b, c = abc(e)
    h = b / 2
    if a != 1 or not h.is_integer or not h:
        raise NoSteps("not x^2 + (even)x + c")
    v = h**2 - c
    s = sp.sqrt(v)
    inside = tex(x + h)
    half = f"Half of ${tex(b)}$ is ${tex(h)}$, squared is ${tex(h**2)}$. Add it to both sides."
    out = [(f"{tex(L)} = {tex(R)}", "Start with the equation.", [e])]
    if L.subs(x, 0) != 0:
        out.append((f"{tex(x**2 + b * x)} = {tex(-c)}", "Move the plain number to the other side.", [e]))
    out.append((f"{tex(x**2 + b * x)} + {tex(h**2)} = {tex(-c)} + {tex(h**2)}", half, [e]))
    out.append((f"({inside})^2 = {tex(v)}", "The left side is now a perfect square.", [e]))
    out.append((f"{inside} = {tex(s)}{OR}{inside} = -{tex(s)}", "Take the square root of both sides, positive and negative.", [x + h - s, x + h + s]))
    lines = [{"tex": t_, "note": n, "solves": [str(q) for q in qs]} for t_, n, qs in out]
    return [*lines, roots_line(e, "Solve each little equation." + _pick(e, answer))]


def formula_lines(src: str, answer: str) -> list[dict]:
    ls, rs = _split(src)
    L, R = parse_expr(ls), parse_expr(rs)
    e = sp.expand(L - R)
    a, b, c = abc(e)
    d = b**2 - 4 * a * c
    if d < 0:
        raise NoSteps("no real roots")
    out = []

    def add(t_, note):
        out.append({"tex": t_, "note": note, "solves": [str(e)]})

    if R != 0:
        add(f"{tex(L)} = {tex(R)}", "Start with the equation.")
    add(f"{tex(e)} = 0", ("Make one side $0$. " if R != 0 else "") + f"Read off $a = {tex(a)}$, $b = {tex(b)}$, $c = {tex(c)}$.")
    add(f"x = \\frac{{-{par(b)} \\pm \\sqrt{{{par(b)}^2 - 4 \\cdot {par(a)} \\cdot {par(c)}}}}}{{2 \\cdot {par(a)}}}", "Put them into the formula. Keep the brackets around negatives.")
    add(f"x = \\frac{{{tex(-b)} \\pm \\sqrt{{{tex(d)}}}}}{{{tex(2 * a)}}}", f"Under the root: ${tex(b**2)} {signed(-4 * a * c)} = {tex(d)}$.")
    s = sp.sqrt(d)
    if s.is_integer:
        add(f"x = \\frac{{{tex(-b)} \\pm {tex(s)}}}{{{tex(2 * a)}}}", f"$\\sqrt{{{tex(d)}}} = {tex(s)}$.")
    note = "One with $+$, one with $-$." if d else "Plus $0$ and minus $0$ are the same, so there's one solution."
    return [*out, roots_line(e, note + _pick(e, answer))]


def expand_lines(src: str) -> list[dict]:
    """a(x + h)^2 + k multiplied out."""
    e = sp.expand(parse_expr(src))
    a, b, _ = abc(e)
    h = b / (2 * a)
    k = sp.expand(e - a * (x + h) ** 2)
    sq = tex(sp.expand((x + h) ** 2))
    A, K = "" if a == 1 else tex(a), f" {signed(k)}" if k else ""
    out = [(f"{A}({tex(x + h)})^2{K}", "Start here."),
           (f"{A}({sq}){K}" if a != 1 else f"{sq}{K}", f"Square the bracket: $({tex(x + h)})({tex(x + h)}) = {sq}$.")]
    if a != 1:
        out.append((f"{tex(sp.expand(a * (x + h) ** 2))}{K}", f"Multiply everything in the bracket by ${tex(a)}$."))
    if K:
        out.append((tex(e), "Combine the plain numbers."))
    return [{"tex": t_, "note": n, "expr": src} for t_, n in out]


# ---------- inverses ----------

INV_RE = re.compile(r"^solve\(Eq\(x, (?P<f>.+)\), y\)$")


def inverse_lines(src: str) -> list[dict]:
    """src: "solve(Eq(x, 3*y + 2), y)", the rule with x and y swapped."""
    m = INV_RE.match(src.strip())
    if not m:
        raise NoSteps("not an inverse")
    fy = m["f"]
    fwd = str(parse_expr(fy).subs(y, x))
    raw = lambda s, v: tex(parse_expr(s.replace("y", v), evaluate=False))  # noqa: E731
    out = [{"tex": f"y = {raw(fy, 'x')}", "note": "Write the function as $y = $ its rule.", "forward": fwd},
           {"tex": f"x = {raw(fy, 'y')}", "note": "Swap $x$ and $y$: the inverse trades inputs and outputs.", "forward": fwd}]
    left, single = "x", True  # TeX of the left side, and whether it's one piece
    node = ast.parse(fy, mode="eval").body
    while not isinstance(node, ast.Name):
        if not isinstance(node, ast.BinOp):
            raise NoSteps("can't peel that")
        on_left = any(isinstance(q, ast.Name) for q in ast.walk(node.left))
        inner, other = (node.left, node.right) if on_left else (node.right, node.left)
        k = tex(sp.nsimplify(ast.unparse(other)))
        op = type(node.op)
        if op in (ast.Add, ast.Sub) and (on_left or op is ast.Add):
            sign, note = ("-", f"Subtract ${k}$ from both sides.") if op is ast.Add else ("+", f"Add ${k}$ to both sides.")
            left, single = f"{left} {sign} {k}", False
        elif op is ast.Mult:
            left, single, note = f"\\frac{{{left}}}{{{k}}}", True, f"Divide both sides by ${k}$."
        elif op is ast.Div and on_left:
            left, single, note = f"{k}{left if single else f'({left})'}", True, f"Multiply both sides by ${k}$."
        else:
            raise NoSteps("can't peel that")
        node = inner
        rest = "y" if isinstance(node, ast.Name) else raw(ast.unparse(node), "y")
        out.append({"tex": f"{left} = {rest}", "note": note, "forward": fwd})
    out[-1]["note"] += " Now $y$ is alone, and that's the inverse."
    return out


def check_forward(lines: list[dict], answer: str) -> list[str]:
    """Putting the inverse into the function must give x back."""
    f, g = parse_expr(lines[0]["forward"]), parse_expr(answer)
    return [] if sp.simplify(f.subs(x, g) - x) == 0 else [f"{answer} doesn't undo {f}"]


# ---------- the box with a missing corner ----------

SQUARE_RE = re.compile(r"^\((-?\d+)/2\)\*\*2$")


def square_box(src: str) -> dict:
    """src: "(8/2)**2", the number that completes x^2 + 8x."""
    m = SQUARE_RE.match(src.strip())
    if not m:
        raise NoSteps("not half squared")
    b = sp.Integer(m[1])
    h = b / 2
    if not h.is_integer:
        raise NoSteps("half isn't whole")
    sides, cells = [x, h], [[x**2, h * x], [h * x, h**2]]
    return {"kind": "polyArea", "params": {
        "mode": "complete", "rows": [tex(s) for s in sides], "cols": [tex(s) for s in sides],
        "cells": [[tex(c) for c in row] for row in cells],
        "notes": [f"Build $x^2 {signed(b * x)}$ as a square.", f"Split ${tex(b * x)}$ into two equal strips: ${tex(h * x)}$ and ${tex(h * x)}$.",
                  f"The missing corner is ${par(h)} \\cdot {par(h)} = {tex(h**2)}$. Now it's $({tex(x + h)})^2$."],
        "sym": {"rows": [str(s) for s in sides], "cols": [str(s) for s in sides], "cells": [[str(c) for c in row] for row in cells]},
    }}


def check_square(visual: dict, answer: str) -> list[str]:
    s = visual["params"]["sym"]
    r, c = [parse_expr(v) for v in s["rows"]], [parse_expr(v) for v in s["cols"]]
    cells = [[parse_expr(v) for v in row] for row in s["cells"]]
    ok = r == c and all(sp.expand(r[i] * c[j] - cells[i][j]) == 0 for i in range(2) for j in range(2))
    return [] if ok and cells[1][1] == parse_expr(answer) else [f"the square's corner isn't {answer}"]


# ---------- which picture for which skill ----------

SKILLS = {"function-notation", "domain-range", "function-shifts", "inverse-functions", "parabolas", "vertex-form",
          "solve-by-square-roots", "completing-the-square", "quadratic-formula"}


def derive(step: dict, skill: str) -> dict | None:
    import json

    from visuals import Unsupported, parse, reduce_steps  # local import: visuals imports this module

    ans = step.get("answer") or {}
    src, typ = ans.get("sympy"), step.get("type")
    if typ not in ("numericInput", "expressionInput") or not src:
        return None
    lines = lambda ls: {"kind": "algebraSteps", "params": {"lines": ls}}  # noqa: E731
    params = json.loads((step.get("widget") or {}).get("params") or "{}")
    try:
        if "equation" in params:
            return lines(algebra_steps.solve_lines(params["equation"]))
        if src.startswith("solve("):
            if skill == "inverse-functions":
                return lines(inverse_lines(src))
            if skill == "completing-the-square":
                return lines(complete_solve(src, ans["value"]))
            if skill == "quadratic-formula":
                return lines(formula_lines(src, ans["value"]))
            return lines(root_lines(src, ans["value"]))
        if skill == "completing-the-square":
            return square_box(src) if SQUARE_RE.match(src) else lines(complete_lines(src))
        if typ == "expressionInput":
            return lines(expand_lines(src)) if skill == "vertex-form" else lines(algebra_steps.rewrite_lines(src))
        steps = reduce_steps(parse(src))
        return {"kind": "exprSteps", "params": {"steps": steps}} if len(steps) > 1 else None
    except (NoSteps, Unsupported, SyntaxError, TypeError, ValueError, AttributeError, ZeroDivisionError, sp.PolynomialError):
        return None
