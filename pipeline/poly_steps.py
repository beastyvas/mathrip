"""Pictures for the exponent, polynomial and factoring skills, derived with SymPy.

  power_lines(expr)      x^3 * x^4, (x^2)^3, x^-3 ... written out, one move per line
  gcf_lines(expr)        6x^2 + 9x -> 3x*2x + 3x*3 -> 3x(2x + 3)
  quadratic_lines(expr)  an equation solved by factoring (expr = 0)
  area(a, b)             the box picture for a product of two sums, or for factoring one

The line builders return the same {"tex", "note", ...} dicts as algebra_steps.py. Each line
carries "expr" (the same value as the answer) or "solves" (equations whose solutions together
are the equation's), and algebra_steps.check_lines re-checks every one. check_area() re-checks
that each cell is its row times its column and that the cells add up to the product.
"""
from __future__ import annotations

import ast
import re
from fractions import Fraction as F

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr

from algebra_steps import NoSteps, tex

x = sp.Symbol("x")


# ---------- powers ----------

def _mono(n: ast.AST) -> tuple[F, dict[str, int]]:
    """A monomial as (number in front, {base: exponent}). Bases are letters or whole numbers."""
    if isinstance(n, ast.Constant) and isinstance(n.value, int):
        return F(n.value), {}
    if isinstance(n, ast.Name):
        return F(1), {n.id: 1}
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
        c, p = _mono(n.operand)
        return -c, p
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow):
        k = ast.literal_eval(n.right)
        if not isinstance(k, int):
            raise NoSteps("not a whole exponent")
        if isinstance(n.left, ast.Name):
            return F(1), {n.left.id: k}
        if isinstance(n.left, ast.Constant) and isinstance(n.left.value, int):
            return F(1), {str(n.left.value): k}
        raise NoSteps("power of something bigger")
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult):
        (c1, p1), (c2, p2) = _mono(n.left), _mono(n.right)
        if set(p1) & set(p2):
            raise NoSteps("a base repeats inside one monomial")
        return c1 * c2, {**p1, **p2}
    raise NoSteps("not a monomial")


def _pw(b: str, k: int) -> str:
    return b if k == 1 else f"{b}^{{{k}}}"


def _num(c: F) -> str:
    return str(c.numerator) if c.denominator == 1 else f"{'-' if c < 0 else ''}\\frac{{{abs(c.numerator)}}}{{{c.denominator}}}"


def _mtex(c: F, pows: dict[str, int]) -> str:
    dot = " \\cdot " if any(b.isdigit() for b in pows) else ""
    parts = [_pw(b, k) for b, k in pows.items() if k != 0]
    if not parts:
        return _num(c)
    body = dot.join(parts)
    if c == 1:
        return body
    return f"-{body}" if c == -1 else f"{_num(c)}{dot}{body}"


def _out(b: str, k: int, cancel: int = 0) -> str:
    return " \\cdot ".join([f"\\cancel{{{b}}}"] * cancel + [b] * (k - cancel))


def _flat(n: ast.AST, op) -> list[ast.AST]:
    return _flat(n.left, op) + _flat(n.right, op) if isinstance(n, ast.BinOp) and isinstance(n.op, op) else [n]


def power_lines(expr: str) -> list[dict]:
    root = ast.parse(expr.strip(), mode="eval").body
    lines: list[dict] = []

    def add(t: str, note: str):
        lines.append({"tex": t, "note": note, "expr": expr})

    if isinstance(root, ast.BinOp) and isinstance(root.op, ast.Pow) and not isinstance(root.left, (ast.Name, ast.Constant)):
        _power_of_power(root, add)
    elif isinstance(root, ast.BinOp) and isinstance(root.op, ast.Div):
        _quotient(root, add)
    elif isinstance(root, ast.BinOp) and isinstance(root.op, ast.Pow) or (
            isinstance(root, ast.BinOp) and isinstance(root.op, ast.Mult) and len(_groups(root)) < 2):
        _negative(root, add)
    elif isinstance(root, ast.BinOp) and isinstance(root.op, ast.Mult):
        _product(root, add)
    else:
        raise NoSteps("no power rule here")
    return lines


def _groups(root) -> list[tuple[F, dict[str, int]]]:
    """Split a flat product into monomials at the point where a base (or the number) repeats."""
    out: list[tuple[F, dict[str, int]]] = []
    c, p = F(1), {}
    started = False
    for f in _flat(root, ast.Mult):
        fc, fp = _mono(f)
        if started and (set(fp) & set(p) or (not fp and p)):
            out.append((c, p))
            c, p = F(1), {}
        c, p, started = c * fc, {**p, **fp}, True
    return [*out, (c, p)]


def _sum_tex(ks: list[int]) -> str:
    return " + ".join(f"({k})" if k < 0 else str(k) for k in ks)


def _product(root, add):
    gs = _groups(root)
    bases = list(dict.fromkeys(b for _, p in gs for b in p))
    paren = any(c != 1 or len(p) > 1 for c, p in gs)
    add(" \\cdot ".join(f"({_mtex(c, p)})" if paren and (c != 1 or len(p) > 1) else _mtex(c, p) for c, p in gs), "Start with the product.")
    coef = F(1)
    for c, _ in gs:
        coef *= c
    if any(c != 1 for c, _ in gs):
        nums = " \\cdot ".join(f"({_num(c)})" if c < 0 else _num(c) for c, _ in gs if c != 1)
        groups = " \\cdot ".join(f"({' \\cdot '.join(_pw(b, p[b]) for _, p in gs if b in p)})" for b in bases)
        add(f"({nums}) \\cdot {groups}", "Order doesn't matter in a product: put the numbers together and the matching letters together.")
    total = {b: [p[b] for _, p in gs if b in p] for b in bases}
    front = "" if coef == 1 else f"{_num(coef)} \\cdot "
    if len(bases) == 1 and all(k > 0 for k in total[bases[0]]) and sum(total[bases[0]]) <= 8:
        b = bases[0]
        add(front + " \\cdot ".join(f"({_out(b, k)})" if k > 1 else b for k in total[b]),
            f"Write each power out and count: that's ${sum(total[b])}$ copies of ${b}$.")
    else:
        add(front + " \\cdot ".join(f"{b}^{{{_sum_tex(ks)}}}" if len(ks) > 1 else _pw(b, ks[0]) for b, ks in total.items()),
            "Same base: add the exponents.")
    result = {b: sum(ks) for b, ks in total.items()}
    add(_mtex(coef, result), _done(result))


def _done(result: dict[str, int]) -> str:
    if any(k == 0 for k in result.values()):
        return "Anything (except $0$) to the power $0$ is $1$."
    return "That's the answer."


def _quotient(root, add):
    (c1, p1), (c2, p2) = _mono(root.left), _mono(root.right)
    if not set(p2) <= set(p1):
        raise NoSteps("a base only on the bottom")
    add(f"\\frac{{{_mtex(c1, p1)}}}{{{_mtex(c2, p2)}}}", "Start with the fraction.")
    c = c1 / c2
    keep = {b: k - p2.get(b, 0) for b, k in p1.items()}
    shared = [b for b in p1 if b in p2]
    if len(p1) == 1 and len(shared) == 1 and 0 < p2[shared[0]] and 0 < p1[shared[0]] and max(p1[shared[0]], p2[shared[0]]) <= 7:
        b = shared[0]
        top, bot = p1[b], p2[b]
        k = min(top, bot)
        front = "" if c == 1 else f"{_num(c)} \\cdot "
        say = "" if c1 == c2 == 1 else f"Divide the numbers: ${_num(c1)} \\div {_num(c2)} = {_num(c)}$. "
        add(f"{front}\\frac{{{_out(b, top, k)}}}{{{_out(b, bot, k)}}}",
            f"{say}Write the powers out. Each ${b}$ on the bottom cancels one on top.")
    else:
        body = " \\cdot ".join(f"{b}^{{{p1[b]} - {p2[b] if p2[b] > 0 else f'({p2[b]})'}}}" if b in p2 else _pw(b, p1[b]) for b in p1)
        say = "" if c1 == c2 == 1 else "Divide the numbers, then "
        add(("" if c == 1 else f"{_num(c)} \\cdot ") + body, (say + "same base: subtract the exponents.").capitalize() if not say else say + "subtract the exponents of matching letters.")
    add(_mtex(c, keep), _done(keep))
    for b, k in keep.items():
        if k < 0 and len(keep) == 1 and c == 1:
            add(f"\\frac{{1}}{{{_pw(b, -k)}}}", f"A negative exponent means the ${b}$'s left over are on the bottom.")


def _power_of_power(root, add):
    n = ast.literal_eval(root.right)
    c, p = _mono(root.left)
    if not isinstance(n, int) or n < 2:
        raise NoSteps("only whole powers from 2 up")
    inner = _mtex(c, p)
    add(f"({inner})^{{{n}}}", "Start with the power.")
    if n <= 4:
        add(" \\cdot ".join([f"({inner})"] * n), f"The outside power ${n}$ means ${n}$ copies multiplied.")
    parts = ([f"({_num(c)})^{{{n}}}" if c < 0 else f"{_num(c)}^{{{n}}}"] if c != 1 else []) + [f"{b}^{{{k} \\cdot {n}}}" for b, k in p.items()]
    add(" \\cdot ".join(parts), "Multiply the exponents" + (", and raise every factor in the brackets." if len(parts) > 1 else "."))
    add(_mtex(c ** n, {b: k * n for b, k in p.items()}), "That's the answer.")


def _negative(root, add):
    (c, p), *rest = _groups(root)
    if rest or not any(k <= 0 for k in p.values()):
        raise NoSteps("nothing to flip")
    add(_mtex(c, p) if all(p.values()) else "".join(["" if c == 1 else _num(c)] + [f"{b}^{{{k}}}" for b, k in p.items()]), "Start here.")
    if any(k == 0 for k in p.values()):
        rest_p = {b: k for b, k in p.items() if k}
        if any(k < 0 for k in rest_p.values()):
            raise NoSteps("zero and negative together")
        add(_mtex(c, rest_p), _done(p))
        return
    top = {b: k for b, k in p.items() if k > 0}
    bot = {b: -k for b, k in p.items() if k < 0}
    add(f"\\frac{{{_mtex(c, top)}}}{{{_mtex(F(1), bot)}}}", "A negative exponent moves that power to the other side of the fraction bar and turns positive.")
    if all(b.isdigit() for b in p):
        v = c
        for b, k in p.items():
            v *= F(int(b)) ** k
        add(_num(v), "Work out the power.")


# ---------- factoring out ----------

def gcf_lines(answer: str) -> list[dict]:
    """answer: the factored form, common factor first, e.g. 3*x*(2*x + 3)."""
    root = parse_expr(answer, evaluate=False)
    fs = list(sp.Mul.make_args(root))
    sums = [f for f in fs if isinstance(f, sp.Add)]
    if len(sums) != 1:
        raise NoSteps("not one common factor")
    inner = sp.expand(sums[0])
    g = sp.Mul(*[f for f in fs if f is not sums[0]])
    if g == 1 or isinstance(g, sp.Add):
        raise NoSteps("no common factor")
    full = sp.expand(g * inner)
    terms = sp.Add(*sp.Add.make_args(inner)).as_ordered_terms()
    pieces = "".join((" - " if t.could_extract_minus_sign() else " + " if i else "") + f"{tex(g)} \\cdot {tex(-t if t.could_extract_minus_sign() else t)}"
                     for i, t in enumerate(terms))
    if g.could_extract_minus_sign():
        raise NoSteps("negative common factor")
    each = [f"${tex(t if not t.could_extract_minus_sign() else -t)}$" for t in sp.Add(*[g * t for t in terms]).as_ordered_terms()]
    names = ", ".join(each[:-1]) + " and " + each[-1]
    return [
        {"tex": tex(full), "note": "Look at what every term shares.", "expr": str(full)},
        {"tex": pieces.strip(), "note": f"The biggest thing that divides {names} is ${tex(g)}$. Split it off each term.", "expr": str(full)},
        {"tex": f"{tex(g)}\\left({tex(inner)}\\right)", "note": f"Write ${tex(g)}$ once in front and keep what's left in the brackets.", "expr": f"({g})*({inner})"},
    ]


# ---------- solving by factoring ----------

def quadratic_lines(lhs: str, rhs: str = "0", pick: str | None = None) -> list[dict]:
    L, R = sp.expand(parse_expr(lhs)), sp.expand(parse_expr(rhs))
    e = sp.expand(L - R)
    if e.free_symbols != {x} or sp.degree(e, x) != 2:
        raise NoSteps("not a quadratic in x")
    if sp.Poly(e, x).LC() < 0:
        e = -e
    f = sp.factor(e)
    c, parts = sp.factor_list(e)
    if any(sp.degree(p, x) != 1 for p, _ in parts):
        raise NoSteps("doesn't factor over the whole numbers")
    out: list[dict] = []

    def add(t, note, *eqs):
        out.append({"tex": t, "note": note, "solves": [str(q) for q in eqs]})

    L0, R0 = parse_expr(lhs, evaluate=False), parse_expr(rhs, evaluate=False)
    add(f"{tex(L0) if not isinstance(L0, sp.Mul) else tex(L0, raw=True)} = {tex(R0)}", "Start with the equation.", L - R)
    if sp.expand(L0) != L0 or R != 0:
        if tex(e) + " = 0" != out[0]["tex"] and not (R == 0 and isinstance(L0, (sp.Mul, sp.Pow))):
            add(f"{tex(e)} = 0", "Move everything to one side so the other side is $0$.", e)
    if tex(f) + " = 0" != out[0]["tex"] and not (R == 0 and isinstance(L0, (sp.Mul, sp.Pow))):
        add(f"{tex(f)} = 0", "Factor.", f)
    facs = [p for p, _ in parts]
    if len(facs) == 1:
        add(f"{tex(facs[0])} = 0", "Both factors are the same, so there's one solution.", facs[0])
    else:
        add(" \\quad\\text{or}\\quad ".join(f"{tex(p)} = 0" for p in facs), "A product is $0$ only when one of its factors is $0$.", *facs)
    roots = [sp.solve(p, x)[0] for p in facs]
    note = {"max": " The question asks for the larger one.", "min": " The question asks for the smaller one."}.get(pick or "", "")
    add(" \\quad\\text{or}\\quad ".join(f"x = {tex(r)}" for r in roots), "Solve each little equation." + note, *[x - r for r in roots])
    return out


def check_solves(lines: list[dict], answer: str) -> list[str]:
    errs, want = [], None
    for i, ln in enumerate(lines):
        got = set()
        for q in ln["solves"]:
            got |= {sp.nsimplify(sp.expand(r)) for r in sp.solve(parse_expr(q), x)}
        want = want or got
        if got != want:
            errs.append(f"line {i} ({ln['tex']}) has solutions {got}, the first line has {want}")
    if sp.nsimplify(sp.expand(parse_expr(answer))) not in (want or set()):
        errs.append(f"the answer {answer} isn't one of {want}")
    return errs


SOLVE_RE = re.compile(r"^solve\((?:Eq\((?P<l>.+), (?P<r>[^,]+)\)|(?P<e>.+)), x\)\[(?P<i>[01])\]$")


def from_solve(src: str) -> list[dict]:
    """Lines for "solve(<quadratic>, x)[0 or 1]", the form solve-by-factoring answers use."""
    m = SOLVE_RE.match(src.strip())
    if not m:
        raise NoSteps("not a solve(...)[i]")
    pick = "max" if m["i"] == "1" else "min"
    return quadratic_lines(m["l"], m["r"], pick) if m["l"] else quadratic_lines(m["e"], "0", pick)


# ---------- the box ----------

def _terms(e: sp.Basic) -> list[sp.Basic]:
    return sp.Poly(e, x).as_expr().as_ordered_terms() if e.has(x) else [e]


def area(a: sp.Basic, b: sp.Basic, mode: str) -> dict:
    """The box for (a)(b): a's terms down the side, b's along the top."""
    a, b = sp.expand(a), sp.expand(b)
    if {*a.free_symbols, *b.free_symbols} != {x}:
        raise NoSteps("the box needs one letter, x")
    rows, cols = _terms(a), _terms(b)
    if not (1 <= len(rows) <= 2 and 2 <= len(cols) <= 3):
        raise NoSteps("the box is at most 2 by 3")
    cells = [[sp.expand(r * c) for c in cols] for r in rows]
    total = sp.expand(a * b)
    T = lambda v: tex(sp.sympify(v))  # noqa: E731
    P = lambda v: f"({T(v)})" if sp.sympify(v).could_extract_minus_sign() else T(v)  # noqa: E731
    flat = [c for row in cells for c in row]
    joined = "".join((" - " if c.could_extract_minus_sign() else " + " if i else "") + T(-c if c.could_extract_minus_sign() else c) for i, c in enumerate(flat)).strip()
    if mode == "multiply":
        notes = ["Put one factor down the side and the other along the top."]
        notes += [f"Multiply ${T(r)}$ by everything on top: " + ", ".join(f"${T(r)} \\cdot {P(c)} = {T(v)}$" for c, v in zip(cols, row, strict=True)) + "."
                  for r, row in zip(rows, cells, strict=True)]
        end = f"Add up the boxes: ${joined}$"
        notes.append(end + (f" $= {T(total)}$." if len(sp.Add.make_args(total)) < len(flat) else "."))
    else:
        if len(rows) != 2 or len(cols) != 2:
            raise NoSteps("factoring box is 2 by 2")
        m1, m2 = cells[0][1], cells[1][0]
        k1, k2 = m1.coeff(x), m2.coeff(x)
        mid, first, last = total.coeff(x, 1), total.coeff(x, 2), total.coeff(x, 0)
        prod = first * last
        why = f"${T(first)} \\cdot {P(last)} = {T(prod)}$" if first != 1 else f"${T(last)}$"
        notes = [
            f"Put ${T(cells[0][0])}$ and ${T(cells[1][1])}$ in opposite corners.",
            f"The other two boxes must add to ${T(mid * x)}$. Which numbers multiply to {why} and add to ${T(mid)}$? ${T(k1)}$ and ${T(k2)}$.",
            f"Now read the sides: what multiplies to make each box? $({T(a)})({T(b)})$.",
        ]
    return {"kind": "polyArea", "params": {
        "mode": mode, "rows": [T(r) for r in rows], "cols": [T(c) for c in cols],
        "cells": [[T(c) for c in row] for row in cells], "notes": notes,
        "sym": {"rows": [str(r) for r in rows], "cols": [str(c) for c in cols], "cells": [[str(c) for c in row] for row in cells]},
    }}


def area_multiply(expr: str) -> dict:
    root = parse_expr(expr, evaluate=False)
    if isinstance(root, sp.Pow) and root.exp == 2 and isinstance(root.base, sp.Add):
        return area(root.base, root.base, "multiply")
    fs = list(sp.Mul.make_args(root))
    sums = [f for f in fs if f.has(sp.Add)]
    rest = sp.Mul(*[f for f in fs if not f.has(sp.Add)])
    if len(sums) == 1 and isinstance(sums[0], sp.Pow):
        raise NoSteps("a square with something in front")
    if len(sums) == 2 and rest == 1:
        a, b = sums
        if len(_terms(sp.expand(a))) > len(_terms(sp.expand(b))):
            a, b = b, a
        return area(a, b, "multiply")
    if len(sums) == 1 and rest != 1:
        return area(rest, sums[0], "multiply")
    raise NoSteps("not a product of two sums")


def area_factor(answer: str) -> dict:
    c, parts = sp.factor_list(parse_expr(answer))
    fs = [p for p, k in parts for _ in range(k)]
    if c != 1 or len(fs) != 2 or any(sp.degree(p, x) != 1 or not p.coeff(x, 0) for p in fs):
        raise NoSteps("not two binomials")
    return area(fs[0], fs[1], "factor")


def factor_after_gcf(answer: str) -> list[dict]:
    """A common number, then two binomials: 2x^2 + 14x + 24 -> 2(x^2 + 7x + 12) -> 2(x + 3)(x + 4)."""
    c, parts = sp.factor_list(parse_expr(answer))
    fs = [p for p, k in parts for _ in range(k)]
    if c == 1 or not c.is_integer or c < 0 or len(fs) != 2 or any(sp.degree(p, x) != 1 for p in fs):
        raise NoSteps("not a number times two binomials")
    inner = sp.expand(fs[0] * fs[1])
    b, k = inner.coeff(x, 1), inner.coeff(x, 0)
    p, q = (f.coeff(x, 0) for f in fs)
    how = (f"Two numbers that multiply to ${tex(k)}$ and add to ${tex(b)}$: ${tex(p)}$ and ${tex(q)}$." if inner.coeff(x, 2) == 1
           else "Factor what's left in the brackets.")
    full = sp.expand(c * inner)
    return [
        {"tex": tex(full), "note": "Look for a common factor before anything else.", "expr": str(full)},
        {"tex": f"{tex(c)}\\left({tex(inner)}\\right)", "note": f"Every number divides by ${tex(c)}$. Pull it out front.", "expr": f"({c})*({inner})"},
        {"tex": tex(c) + "".join(f"\\left({tex(f)}\\right)" for f in fs), "note": how, "expr": f"({c})*({fs[0]})*({fs[1]})"},
    ]


def check_area(visual: dict, answer: str) -> list[str]:
    s = visual["params"]["sym"]
    rows, cols = [parse_expr(v) for v in s["rows"]], [parse_expr(v) for v in s["cols"]]
    errs, total = [], sp.Integer(0)
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            cell = parse_expr(s["cells"][i][j])
            total += cell
            if sp.expand(r * c - cell) != 0:
                errs.append(f"box cell {i},{j} is {cell}, not {r} times {c}")
    if sp.expand(total - parse_expr(answer)) != 0:
        errs.append(f"the boxes add to {sp.expand(total)}, the answer is {answer}")
    return errs


# ---------- which picture for which skill ----------

POWERS = {"multiply-divide-powers", "powers-of-powers", "negative-exponents"}
PRODUCTS = {"multiply-polynomials", "special-products"}
FACTORS = {"factor-trinomials", "difference-of-squares", "factor-leading-coefficient"}
SKILLS = POWERS | PRODUCTS | FACTORS | {"factor-gcf", "solve-by-factoring"}


def derive(step: dict, skill_id: str) -> dict | None:
    ans = step.get("answer") or {}
    src = ans.get("sympy")
    if step.get("type") not in ("expressionInput", "numericInput") or not src:
        return None
    steps = lambda lines: {"kind": "algebraSteps", "params": {"lines": lines}}  # noqa: E731
    try:
        if skill_id in POWERS:
            return steps(power_lines(src))
        if skill_id == "solve-by-factoring":
            return steps(from_solve(src))
        if step["type"] != "expressionInput":
            return None
        if skill_id == "factor-gcf":
            return steps(gcf_lines(ans["value"]))
        if skill_id in PRODUCTS:
            return area_multiply(src)
        if skill_id in FACTORS:
            try:
                return area_factor(ans["value"])
            except NoSteps:
                return steps(factor_after_gcf(ans["value"]))
    except (NoSteps, SyntaxError, TypeError, ValueError, AttributeError, sp.PolynomialError):
        return None
    return None
