"""Verify the interactive step types (graphPlot, sliderExplore, numberLine, matchPairs, fillBlanks).

Each step stores its setup as JSON in step.widget.params; the shapes match src/content/widgets.ts.
check(step, parse, equivalent) returns (errors, katex_segments). Every answer is recomputed with SymPy:

graphPlot (points)  answer.kind "point", value "(2, 3); (-1, 4)"; answer.sympy evaluates to the same
                    point(s) (e.g. "solve([y - 2*x - 1, x - 1], [x, y])"). Points must be on the snap grid
                    and inside the view, and there must be exactly params.count of them.
graphPlot (line)    answer.kind "expression", value "2*x + 1"; answer.sympy equivalent. The line must be
                    linear in x and pass through two snap-grid points inside the view, so it can be drawn.
sliderExplore       answer.kind "set", value "a=2, b=1". Each value is on its slider's grid and range and
                    differs from the start; f with those values passes through every target, and the
                    targets pin the sliders down to that one solution.
numberLine          answer.kind "set", value an inequality ("x > 3", "-2 < x <= 4"); answer.sympy is an
                    inequality whose solution set over the reals must equal the key's. Endpoints sit on
                    the line's grid inside [min, max], and params.markers matches the number of endpoints.
matchPairs          answer.kind "sequence", value "2,0,1" (for each left item, its partner's index on
                    the right). Math pairs are checked to be equivalent and no other right item may also
                    fit; non-math pairs need answer.sympy, a value for every item: [[left], [right as shown]].
fillBlanks          answer.kind "sequence", value: token index per blank. The filled template must be a
                    true identity (or answer.sympy must hold), and no other choice of tokens may make it true.
"""
from __future__ import annotations

import itertools
import json
import re
from fractions import Fraction

import sympy as sp

KINDS = {"graphPlot", "sliderExplore", "numberLine", "matchPairs", "fillBlanks"}
X = sp.Symbol("x")
MATH = re.compile(r"(?<!\\)\$(.+?)(?<!\\)\$", re.S)


def _segments(text: str) -> list[tuple[str, bool]]:
    return [(m.group(1), False) for m in MATH.finditer(text)]


def _on_grid(v: float, step: float, origin: float = 0.0) -> bool:
    k = (v - origin) / step
    return abs(k - round(k)) < 1e-9


def _num(s: str) -> float:
    return float(Fraction(s.strip()))


def parse_points(value: str) -> list[tuple[float, float]]:
    out = []
    for m in re.finditer(r"\(\s*([-\d./]+)\s*,\s*([-\d./]+)\s*\)", value):
        out.append((_num(m.group(1)), _num(m.group(2))))
    return out


def _sympy_points(v) -> list[tuple[float, float]]:
    """solve(...) output (dict, list of tuples/dicts, tuple) -> list of (x, y)."""
    if isinstance(v, dict):
        keys = sorted(v, key=str)
        return [tuple(float(v[k]) for k in keys)]  # type: ignore[misc]
    if isinstance(v, (list, sp.FiniteSet, set)):
        pts = []
        for item in v:
            pts += _sympy_points(item)
        return pts
    if isinstance(v, (tuple, sp.Tuple, sp.Point)):
        return [(float(v[0]), float(v[1]))]
    raise ValueError(f"can't read points from {v!r}")


def parse_assign(value: str) -> dict[str, float]:
    out = {}
    for part in value.split(","):
        name, _, val = part.partition("=")
        out[name.strip()] = _num(val)
    return out


REL = {"<": sp.StrictLessThan, "<=": sp.LessThan, ">": sp.StrictGreaterThan, ">=": sp.GreaterThan}


def inequality_set(text: str, var: sp.Symbol, parse) -> sp.Set:
    """'x > 3' / '-2 < x <= 4' / '3 >= x' -> a SymPy set over the reals."""
    parts = re.split(r"(<=|>=|<|>)", text.replace(" ", ""))
    if len(parts) not in (3, 5):
        raise ValueError(f"can't read inequality {text!r}")
    exprs = [parse(p) for p in parts[0::2]]
    ops = parts[1::2]
    rels = [REL[op](exprs[i], exprs[i + 1]) for i, op in enumerate(ops)]
    return solve_set(sp.And(*rels), var)


def solve_set(rel, var: sp.Symbol) -> sp.Set:
    """Solution set over the reals of a relational, or an And of them."""
    if isinstance(rel, sp.And):
        return sp.Intersection(*(solve_set(r, var) for r in rel.args))
    return sp.solveset(rel, var, sp.S.Reals)


def check(step: dict, parse, equivalent) -> tuple[list[str], list[tuple[str, str, bool]]]:
    sid, stype, ans = step["id"], step["type"], step["answer"]
    errs: list[str] = []
    katex: list[tuple[str, str, bool]] = []
    try:
        p = json.loads((step.get("widget") or {}).get("params") or "{}")
    except json.JSONDecodeError as exc:
        return [f"{sid}: widget.params is not JSON ({exc})"], []
    if (step.get("widget") or {}).get("kind") != stype:
        errs.append(f"{sid}: widget.kind must be {stype}")
    try:
        fn = {"graphPlot": _graph, "sliderExplore": _slider, "numberLine": _line,
              "matchPairs": _match, "fillBlanks": _blanks}[stype]
        fn(sid, step, ans, p, parse, equivalent, errs, katex)
    except Exception as exc:  # noqa: BLE001
        errs.append(f"{sid}: {stype} check failed: {exc}")
    return errs, katex


def _in_view(pt, view) -> bool:
    (x0, x1), (y0, y1) = view["x"], view["y"]
    return x0 <= pt[0] <= x1 and y0 <= pt[1] <= y1


def _graph(sid, step, ans, p, parse, equivalent, errs, katex):
    mode, view, snap = p["mode"], p["view"], p.get("snap", 1)
    for ln in p.get("lines", []):
        parse(ln["sympy"])
        katex.append((f"{sid}.widget", ln["tex"], False))
    if mode == "points":
        if ans["kind"] != "point":
            errs.append(f"{sid}: graphPlot points needs answer.kind point")
            return
        key = parse_points(ans["value"])
        if len(key) != p.get("count", 1):
            errs.append(f"{sid}: {len(key)} key points but count is {p.get('count', 1)}")
        for pt in key:
            if not _in_view(pt, view):
                errs.append(f"{sid}: key point {pt} is outside the view")
            if not (_on_grid(pt[0], snap) and _on_grid(pt[1], snap)):
                errs.append(f"{sid}: key point {pt} is not on the snap grid ({snap})")
        if not ans.get("sympy"):
            errs.append(f"{sid}: graphPlot needs answer.sympy to recompute the point(s)")
            return
        indep = sorted(_sympy_points(parse(ans["sympy"])))
        if [tuple(round(c, 9) for c in q) for q in indep] != [tuple(round(c, 9) for c in q) for q in sorted(key)]:
            errs.append(f"{sid}: answer.sympy gives {indep}, key is {sorted(key)}")
        return
    if ans["kind"] != "expression":
        errs.append(f"{sid}: graphPlot line needs answer.kind expression")
        return
    f = parse(ans["value"])
    if f.free_symbols - {X} or sp.degree(sp.expand(f), X) > 1:
        errs.append(f"{sid}: line answer {ans['value']} is not linear in x")
        return
    if not ans.get("sympy") or not equivalent(f, parse(ans["sympy"])):
        errs.append(f"{sid}: line key {f} != answer.sympy {ans.get('sympy')}")
    grid = []
    x = view["x"][0]
    while x <= view["x"][1] + 1e-9:
        y = float(f.subs(X, x))
        if _on_grid(y, snap) and _in_view((x, y), view):
            grid.append((x, y))
        x += snap
    if len(grid) < 2:
        errs.append(f"{sid}: line {f} passes through fewer than two grid points in view")


def _slider(sid, step, ans, p, parse, equivalent, errs, katex):
    if ans["kind"] != "set":
        errs.append(f"{sid}: sliderExplore needs answer.kind set")
        return
    f = parse(p["f"])
    names = [s["name"] for s in p["sliders"]]
    syms = {n: sp.Symbol(n) for n in names}
    if f.free_symbols - {X} - set(syms.values()):
        errs.append(f"{sid}: f has unknown symbols {f.free_symbols}")
    for n in names:
        if "{" + n + "}" not in p["tex"]:
            errs.append(f"{sid}: tex has no {{{n}}} placeholder")
    tex_sample = p["tex"]
    for n in names:
        tex_sample = tex_sample.replace("{" + n + "}", "2")
    katex.append((f"{sid}.widget", tex_sample, False))
    key = parse_assign(ans["value"])
    if set(key) != set(names):
        errs.append(f"{sid}: key names {sorted(key)} != sliders {sorted(names)}")
        return
    for s in p["sliders"]:
        v = key[s["name"]]
        if not s["min"] <= v <= s["max"]:
            errs.append(f"{sid}: {s['name']}={v} outside [{s['min']}, {s['max']}]")
        if not _on_grid(v, s["step"], s["min"]):
            errs.append(f"{sid}: {s['name']}={v} not on the slider grid")
        if not _on_grid(s["start"], s["step"], s["min"]):
            errs.append(f"{sid}: start of {s['name']} not on the slider grid")
    if all(abs(key[s["name"]] - s["start"]) < 1e-9 for s in p["sliders"]):
        errs.append(f"{sid}: sliders start on the answer")
    targets = p.get("targets", [])
    if not targets:
        errs.append(f"{sid}: sliderExplore needs targets to verify against")
        return
    for t in targets:
        if not _in_view(t, p["view"]):
            errs.append(f"{sid}: target {t} outside the view")
    eqs = [sp.Eq(f.subs(X, sp.nsimplify(tx)), sp.nsimplify(ty)) for tx, ty in targets]
    sols = sp.solve(eqs, list(syms.values()), dict=True)
    if len(sols) != 1 or set(sols[0]) != set(syms.values()):
        errs.append(f"{sid}: targets don't pin the sliders to one answer (solutions: {sols})")
        return
    for n, s in syms.items():
        if abs(float(sols[0][s]) - key[n]) > 1e-9:
            errs.append(f"{sid}: targets give {n}={sols[0][s]}, key says {key[n]}")
    if ans.get("sympy"):
        indep = parse_assign(ans["sympy"])
        if indep != key:
            errs.append(f"{sid}: answer.sympy {indep} != key {key}")


def _line(sid, step, ans, p, parse, equivalent, errs, katex):
    if ans["kind"] != "set":
        errs.append(f"{sid}: numberLine needs answer.kind set")
        return
    var = sp.Symbol(p.get("variable", "x"))
    key = inequality_set(ans["value"], var, parse)
    if not ans.get("sympy"):
        errs.append(f"{sid}: numberLine needs answer.sympy (an inequality to solve)")
        return
    expr = parse(ans["sympy"])
    indep = solve_set(expr, var)
    if indep != key:
        errs.append(f"{sid}: solving {ans['sympy']} gives {indep}, key is {key}")
    if not isinstance(key, sp.Interval):
        errs.append(f"{sid}: key {key} is not a single interval")
        return
    ends = [e for e in (key.start, key.end) if e.is_finite]
    if len(ends) != p["markers"]:
        errs.append(f"{sid}: {len(ends)} finite endpoints but markers is {p['markers']}")
    for e in ends:
        if not p["min"] <= float(e) <= p["max"]:
            errs.append(f"{sid}: endpoint {e} outside [{p['min']}, {p['max']}]")
        if not _on_grid(float(e), p.get("step", 1), p["min"]):
            errs.append(f"{sid}: endpoint {e} not on the line's grid")


def _try_math(text: str, parse):
    from verify import strip_math  # local import: verify imports this module

    t = text.strip()
    if not (t.startswith("$") and t.endswith("$") and t.count("$") == 2) and not re.fullmatch(r"-?\d+(\.\d+)?(/\d+)?", t):
        return None
    try:
        s = strip_math(t)
        if "=" in s:
            lhs, rhs = s.split("=", 1)
            return sp.Eq(parse(lhs), parse(rhs), evaluate=False)
        return parse(s)
    except Exception:  # noqa: BLE001
        return None


def _same(a, b, equivalent) -> bool:
    if isinstance(a, sp.Equality) or isinstance(b, sp.Equality):
        if not (isinstance(a, sp.Equality) and isinstance(b, sp.Equality)):
            return False
        return equivalent(a.lhs - a.rhs, b.lhs - b.rhs) or equivalent(a.lhs - a.rhs, b.rhs - b.lhs)
    return equivalent(a, b)


def _match(sid, step, ans, p, parse, equivalent, errs, katex):
    left, right = p["left"], p["right"]
    for t in left + right:
        katex += [(f"{sid}.widget", s, d) for s, d in _segments(t)]
    if ans["kind"] != "sequence":
        errs.append(f"{sid}: matchPairs needs answer.kind sequence")
        return
    key = [int(i) for i in ans["value"].split(",")]
    if len(left) != len(right) or sorted(key) != list(range(len(right))):
        errs.append(f"{sid}: {key} is not a pairing of {len(left)} left and {len(right)} right items")
        return
    if key == list(range(len(key))):
        errs.append(f"{sid}: right column is shown already in order; shuffle it")
    L = [_try_math(t, parse) for t in left]
    R = [_try_math(t, parse) for t in right]
    if all(v is not None for v in L + R):
        for i, r in enumerate(key):
            if not _same(L[i], R[r], equivalent):
                errs.append(f"{sid}: pair {left[i]!r} / {right[r]!r} is not equivalent")
            for j in range(len(right)):
                if j != r and _same(L[i], R[j], equivalent):
                    errs.append(f"{sid}: {left[i]!r} also matches {right[j]!r}")
        return
    if not ans.get("sympy"):
        errs.append(f"{sid}: pairs aren't all math; answer.sympy must give a value for each item, as [[left], [right]]")
        return
    # What each item stands for, in the order shown, so a wrong pairing can't pass.
    lv, rv = parse(ans["sympy"])
    if len(lv) != len(left) or len(rv) != len(right):
        errs.append(f"{sid}: answer.sympy needs {len(left)} left and {len(right)} right values")
        return
    for i, r in enumerate(key):
        for j in range(len(right)):
            if (sp.simplify(sp.Matrix([lv[i]]) - sp.Matrix([rv[j]])).is_zero_matrix is True) != (j == r):
                errs.append(f"{sid}: {left[i]!r} {'isn\'t' if j == r else 'also equals'} {right[j]!r}")


def _blanks(sid, step, ans, p, parse, equivalent, errs, katex):
    template, tokens = p["template"], p["tokens"]
    n = template.count("[]")
    for t in tokens:
        katex += [(f"{sid}.widget", s, d) for s, d in _segments(t)]
    katex += [(f"{sid}.widget", s, d) for s, d in _segments(template.replace("[]", " "))]
    if any("[]" in m.group(1) for m in MATH.finditer(template)):
        errs.append(f"{sid}: a blank sits inside $...$ math")
    if ans["kind"] != "sequence":
        errs.append(f"{sid}: fillBlanks needs answer.kind sequence")
        return
    key = [int(i) for i in ans["value"].split(",")]
    if len(key) != n or any(not 0 <= i < len(tokens) for i in key) or len(set(key)) != n:
        errs.append(f"{sid}: key {key} doesn't fill {n} blanks with distinct tokens")
        return
    if len(tokens) <= n:
        errs.append(f"{sid}: needs at least one spare token")

    def truth(choice) -> bool | None:
        parts = template.split("[]")
        text = parts[0] + "".join(tokens[c] + parts[i + 1] for i, c in enumerate(choice))
        s = re.sub(r"\\[,;! ]", " ", text.replace("$", " "))
        s = s.replace("\\cdot", "*").replace("\\times", "*")
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s).replace("{", "(").replace("}", ")")
        if s.count("=") != 1:
            return None
        lhs, rhs = s.split("=")
        try:
            return equivalent(parse(lhs), parse(rhs))
        except Exception:  # noqa: BLE001
            return None

    ok = truth(key)
    if ok is None:
        if not ans.get("sympy") or parse(ans["sympy"]) is not sp.true:
            errs.append(f"{sid}: template isn't an identity SymPy can read; answer.sympy must hold")
        return
    if not ok:
        errs.append(f"{sid}: filled template is not true")
        return
    key_text = [tokens[i] for i in key]
    for choice in itertools.permutations(range(len(tokens)), n):
        if [tokens[i] for i in choice] != key_text and truth(choice):
            errs.append(f"{sid}: tokens {[tokens[i] for i in choice]} also make it true")
            return
