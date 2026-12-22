"""Step-by-step algebra for the "Why?" panel, derived with SymPy (never written by hand).

  solve_lines(equation, rel)  a linear equation or inequality in x, one move per line
  rewrite_lines(expr)         an expression: distribute, then combine like terms

Each line is {"tex", "note"} for the app, plus the SymPy text the pipeline re-checks:
equation lines carry "lhs"/"rhs"/"rel", expression lines carry "expr". check_lines()
confirms every line keeps the same solution (or the same value) and ends on the answer.
"""
from __future__ import annotations

import ast

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr

x, y = sp.symbols("x y")
FLIP = {"<": ">", ">": "<", "\\le": "\\ge", "\\ge": "\\le", "=": "="}


class NoSteps(Exception):
    pass


def tex(e: sp.Basic, raw: bool = False) -> str:
    """raw: keep the order as written (unevaluated input). Otherwise x terms come first."""
    return sp.latex(e, order="none") if raw else sp.latex(e)


def split_equation(eq: str) -> tuple[str, str]:
    """'lhs - (rhs)' or 'Eq(lhs, rhs)' -> ('lhs', 'rhs'); an expression with no top-level minus means '= 0'."""
    node = ast.parse(eq.strip(), mode="eval").body
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Sub):
        return ast.unparse(node.left), ast.unparse(node.right)
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "Eq":
        return ast.unparse(node.args[0]), ast.unparse(node.args[1])
    return eq, "0"


def _line(L, R, rel, note, raw=False):
    return {"tex": f"{tex(L, raw)} {rel} {tex(R, raw)}", "note": note, "lhs": str(L), "rhs": str(R), "rel": rel}


def _num(v) -> str:
    return tex(sp.nsimplify(v))


def solve_lines(eq: str, rel: str = "=") -> list[dict]:
    ls, rs = split_equation(eq)
    L0, R0 = parse_expr(ls, evaluate=False), parse_expr(rs, evaluate=False)
    L, R = sp.expand(parse_expr(ls)), sp.expand(parse_expr(rs))
    if (L - R).free_symbols != {x} or sp.degree(L - R, x) != 1:
        raise NoSteps("not linear in x")
    what = "inequality" if rel != "=" else "equation"
    lines = [_line(L0, R0, rel, f"Start with the {what}.", raw=True)]
    brackets = any(isinstance(a, sp.Mul) and a.has(sp.Add)
                   for side in (L0, R0) for a in sp.Add.make_args(side))
    combined = any(len(sp.Add.make_args(s0)) != len(sp.Add.make_args(s1)) for s0, s1 in ((L0, L), (R0, R)))
    if brackets or combined:
        lines.append(_line(L, R, rel, "Distribute, then combine like terms." if brackets else "Combine like terms on each side."))
    if L.coeff(x) == 0 and R.coeff(x) != 0:
        L, R, rel = R, L, FLIP[rel]
        lines.append(_line(L, R, rel, "Swap the sides so $x$ is on the left." + (" The sign turns around with them." if rel != "=" else "")))
    c = R.coeff(x)
    if c != 0:
        L, R = sp.expand(L - c * x), sp.expand(R - c * x)
        verb = f"Subtract ${tex(c * x)}$ from" if c > 0 else f"Add ${tex(-c * x)}$ to"
        lines.append(_line(L, R, rel, f"{verb} both sides to get the $x$ terms together."))
    k = L.subs(x, 0)
    if k != 0:
        L, R = sp.expand(L - k), sp.expand(R - k)
        verb = f"Subtract ${_num(k)}$ from" if k > 0 else f"Add ${_num(-k)}$ to"
        lines.append(_line(L, R, rel, f"{verb} both sides."))
    a = L.coeff(x)
    if a == 0:
        raise NoSteps("x cancels")
    if a != 1:
        flip = a < 0 and rel != "="
        new_rel = FLIP[rel] if flip else rel
        q = 1 / a
        if q.is_integer and abs(q) != 1:
            note = f"Multiply both sides by ${_num(q)}$."
        else:
            note = f"Divide both sides by ${_num(a)}$."
        if flip:
            note += " Dividing by a negative flips the sign."
        L, R, rel = x, sp.nsimplify(R / a), new_rel
        lines.append(_line(L, R, rel, note))
    lines[-1]["note"] += f" So $x {rel} {tex(R)}$." if len(lines) > 1 else ""
    if len(lines) < 2:
        raise NoSteps("nothing to step through")
    return lines


def _degree_first(term: sp.Basic):
    """x terms before y terms before plain numbers."""
    deg = sp.Poly(term, x, y).degree_list() if term.free_symbols else (0, 0)
    return (-sum(deg), -deg[0])


def rewrite_lines(expr: str) -> list[dict]:
    e0 = parse_expr(expr, evaluate=False)
    final = sp.expand(parse_expr(expr))
    if not (final.free_symbols <= {x, y}) or final.free_symbols == set():
        raise NoSteps("not a polynomial in x, y")
    lines = [{"tex": tex(e0, raw=True), "note": "Start with the expression.", "expr": str(e0)}]
    terms = sp.Add.make_args(e0)
    if any(isinstance(t, sp.Mul) and t.has(sp.Add) for t in terms):
        # keep the distributed terms side by side, uncombined
        parts = [p for t in terms for p in sorted(sp.Add.make_args(sp.expand(t)), key=_degree_first)]
        spread = sp.Add(*parts, evaluate=False)
        minus = any(isinstance(t, sp.Mul) and t.could_extract_minus_sign() and t.has(sp.Add) for t in terms)
        note = "Distribute: multiply into every term in the brackets."
        if minus:
            note += " A minus in front flips each sign inside."
        lines.append({"tex": tex(spread, raw=True), "note": note, "expr": str(spread)})
    if tex(final) != lines[-1]["tex"]:
        lines.append({"tex": tex(final), "note": "Combine like terms: add the coefficients of matching terms.", "expr": str(final)})
    if len(lines) < 2:
        raise NoSteps("nothing to rewrite")
    return lines


def check_lines(lines: list[dict], answer: str) -> list[str]:
    """Every line must keep the answer: same solution for equations, same value for expressions."""
    if lines and "solves" in lines[0]:
        from poly_steps import check_solves  # local import: poly_steps imports this module

        return check_solves(lines, answer)
    if lines and "forward" in lines[0]:
        from quad_steps import check_forward

        return check_forward(lines, answer)
    errs = []
    key = parse_expr(answer)
    for i, ln in enumerate(lines):
        try:
            if "expr" in ln:
                if sp.simplify(parse_expr(ln["expr"]) - key) != 0:
                    errs.append(f"line {i} ({ln['tex']}) is not equal to the answer")
            else:
                sol = sp.solve(sp.Eq(parse_expr(ln["lhs"]), parse_expr(ln["rhs"])), x)
                if len(sol) != 1 or sp.simplify(sol[0] - key) != 0:
                    errs.append(f"line {i} ({ln['tex']}) solves to {sol}, answer is {answer}")
        except Exception as exc:  # noqa: BLE001
            errs.append(f"line {i} can't be checked ({exc})")
    last = lines[-1]
    if "lhs" in last and not (last["lhs"] == "x"):
        errs.append("the last line doesn't isolate x")
    return errs
