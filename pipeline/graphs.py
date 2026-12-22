"""Graph pictures for the coordinate-plane and line skills (units 5 and 6).

derive(step, skill_id) reads the lines and points written in the prompt, works out the
feature the question asks about (a slope triangle, an intercept, a crossing point, the
answer line...) and returns a "graph" scene:

  axes    the two axis letters, e.g. ["t", "h"]
  view    {"x": [lo, hi], "y": [lo, hi], "step": [sx, sy]}
  lines   [{"m", "b", "tex", "dashed"}]          y = m x + b (numbers as "p/q" strings)
  points  [{"x", "y", "label"}]
  marks   [{"type": "riseRun"|"segment"|"walk"|"polygon", ...}]
  frames  [{"note", "show": ["l0", "p1", "m0"...], "focus": "p1" | None}]
  ask     {"what": ..., "of": id}   what the last frame claims, re-checked by check()

check(step) recomputes the claim from the scene's own numbers and compares it with the
step's verified answer, so a picture can never point at a wrong answer.
"""
from __future__ import annotations

import re
from fractions import Fraction as F

import sympy as sp
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

GRAPH_SKILLS = {
    "coordinate-plane", "graph-by-points", "intercepts", "slope", "slope-intercept-form",
    "point-slope-form", "parallel-perpendicular", "systems-by-graphing",
}

TRANSFORMS = standard_transformations + (implicit_multiplication_application,)
NUM = r"-?\d+(?:\.\d+)?"
POINT_RE = re.compile(rf"\(\s*({NUM}|k)\s*,\s*({NUM}|k)\s*\)")
SLOPE_RE = re.compile(r"slope (?:of )?\$(-?\\frac\{\d+\}\{\d+\}|-?\d+)\$")
YINT_RE = re.compile(r"\$y\$-intercept \$(-?\d+)\$")


class NoGraph(Exception):
    pass


# ---------- numbers and TeX ----------

def fr(v) -> F:
    if isinstance(v, F):
        return v
    if isinstance(v, sp.Basic):
        v = sp.nsimplify(v)
        if not v.is_Rational:
            raise NoGraph(f"not rational: {v}")
        return F(int(v.p), int(v.q))
    return F(str(v))


def s(v: F) -> str:
    """A number as stored in the scene: "3", "-1/2"."""
    return str(fr(v))


def t(v: F) -> str:
    """A number as TeX."""
    v = fr(v)
    if v.denominator == 1:
        return str(v.numerator)
    sign = "-" if v < 0 else ""
    return f"{sign}\\frac{{{abs(v.numerator)}}}{{{v.denominator}}}"


def pa(v) -> str:
    """TeX for a number written after an operator: negatives in parentheses."""
    return f"\\left({t(v)}\\right)" if fr(v) < 0 else t(v)


def pt(x, y) -> str:
    return f"$({t(x)}, {t(y)})$"


def line_tex(m: F, b: F, ind="x", dep="y") -> str:
    if m == 0:
        rhs = t(b)
    else:
        coef = "" if m == 1 else "-" if m == -1 else t(m)
        rhs = f"{coef}{ind}"
        if b:
            rhs += f" {'+' if b > 0 else '-'} {t(abs(b))}"
    return f"{dep} = {rhs}"


# ---------- reading the prompt ----------

def latex_to_sympy(tex: str) -> str:
    tex = tex.replace("\\left", "").replace("\\right", "").replace("\\cdot", "*").replace("\\,", "")
    while "\\frac{" in tex:
        tex = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", tex)
    if "\\" in tex:
        raise NoGraph(f"unsupported TeX: {tex}")
    return tex


def parse_side(side: str) -> sp.Expr:
    letters = {c: sp.Symbol(c) for c in set(re.findall(r"[A-Za-z]", side))}
    return parse_expr(latex_to_sympy(side), local_dict=letters, transformations=TRANSFORMS)


def segments(text: str) -> list[str]:
    return re.findall(r"\$([^$]+)\$", text)


def read(prompt: str):
    """Lines, points, given values and the plain numbers written in the prompt."""
    lines, points, given, numbers = [], [], {}, []
    for seg in segments(prompt):
        for m in POINT_RE.finditer(seg):
            points.append(tuple(None if g == "k" else F(g) for g in m.groups()))
        if re.fullmatch(NUM, seg.strip()):
            numbers.append(F(seg.strip()))
            continue
        parts = [seg] if seg.count("=") <= 1 else [p for p in seg.split(",")]
        for part in parts:
            if part.count("=") != 1 or POINT_RE.search(part) or re.search(r"<|>|\\le|\\ge|\\ne", part):
                continue
            try:
                lhs, rhs = (parse_side(x) for x in part.split("="))
            except (NoGraph, SyntaxError, TypeError, sp.SympifyError, TokenError):
                continue
            syms = (lhs - rhs).free_symbols
            if len(syms) == 1 and isinstance(lhs, sp.Symbol) and rhs.is_number:
                given[str(lhs)] = fr(rhs)
                continue
            if len(syms) != 2:
                continue
            names = {str(x) for x in syms}
            if isinstance(lhs, sp.Symbol):
                dep = lhs
            elif names == {"x", "y"}:
                dep = sp.Symbol("y")
            else:
                continue
            (ind,) = syms - {dep}
            sol = sp.solve(sp.Eq(lhs, rhs), dep)
            if len(sol) != 1:
                continue
            poly = sp.Poly(sp.expand(sol[0]), ind)
            if poly.degree() > 1:
                continue
            m, b = fr(poly.coeff_monomial(ind)), fr(poly.coeff_monomial(1))
            lines.append({"m": m, "b": b, "tex": part.strip(), "ind": str(ind), "dep": str(dep)})
    return lines, points, given, numbers


from tokenize import TokenError  # noqa: E402  (used in read's except)


# ---------- building a scene ----------

class Scene:
    def __init__(self, axes=("x", "y")):
        self.axes = list(axes)
        self.lines: list[dict] = []
        self.points: list[dict] = []
        self.curves: list[dict] = []  # filled by curves.py
        self.marks: list[dict] = []
        self.frames: list[dict] = []
        self.ask = {"what": "none", "of": None}
        self.question = False  # may the question show frame 0 (the prompt's own points)?

    def line(self, m, b, tex=None, dashed=False) -> str:
        self.lines.append({"m": fr(m), "b": fr(b), "tex": tex or line_tex(fr(m), fr(b), *self.axes), "dashed": dashed})
        return f"l{len(self.lines) - 1}"

    def point(self, x, y, label=None) -> str:
        x, y = fr(x), fr(y)
        self.points.append({"x": x, "y": y, "label": label if label is not None else f"({t(x)}, {t(y)})"})
        return f"p{len(self.points) - 1}"

    def mark(self, **m) -> str:
        self.marks.append(m)
        return f"m{len(self.marks) - 1}"

    def frame(self, note: str, show: list[str], focus: str | None = None):
        self.frames.append({"note": note, "show": list(show), "focus": focus})

    def view(self, extra=()):
        xs, ys = [F(0)], [F(0)]
        for p in self.points:
            xs.append(p["x"])
            ys.append(p["y"])
        for m in self.marks:
            for key in ("from", "to"):
                if key in m:
                    xs.append(m[key][0])
                    ys.append(m[key][1])
            for q in m.get("pts", []):
                xs.append(q[0])
                ys.append(q[1])
        for ln in self.lines:
            ys.append(ln["b"])
        for x, y in extra:
            xs.append(x)
            ys.append(y)

        def rng(vals):
            lo, hi = min(vals), max(vals)
            span = max(hi - lo, F(4))
            step = next(c for c in (1, 2, 5, 10, 20, 25, 50, 100, 200, 500) if span / c <= 10)
            lo = (lo // step - 1) * step
            hi = (-(-hi // step) + 1) * step
            return [int(lo), int(hi)], step

        xr, sx = rng(xs)
        yr, sy = rng(ys)
        return {"x": xr, "y": yr, "step": [sx, sy]}

    def out(self, extra=()) -> dict:
        if len(self.frames) < 2:
            raise NoGraph("needs at least two frames")
        conv = lambda d: {k: (s(v) if isinstance(v, F) else [s(a) for a in v] if isinstance(v, tuple) else v) for k, v in d.items()}  # noqa: E731
        marks = []
        for m in self.marks:
            mm = {}
            for k, v in m.items():
                if k == "pts":
                    mm[k] = [[s(a), s(b)] for a, b in v]
                elif isinstance(v, tuple):
                    mm[k] = [s(a) for a in v]
                elif isinstance(v, F):
                    mm[k] = s(v)
                else:
                    mm[k] = v
            marks.append(mm)
        return {"kind": "graph", "params": {
            "axes": self.axes,
            "view": self.view(extra),
            "lines": [conv(ln) for ln in self.lines],
            "points": [conv(p) for p in self.points],
            **({"curves": self.curves} if self.curves else {}),
            "marks": marks,
            "frames": self.frames,
            "ask": self.ask,
            "question": self.question and bool(self.frames[0]["show"]) and all(i.startswith("p") for i in self.frames[0]["show"]),
        }}


def rise_run(sc: Scene, a, b, show: list[str], close: str) -> str:
    """Add a rise/run triangle from a to b and its two frames; returns the mark id."""
    (x1, y1), (x2, y2) = a, b
    run, rise = x2 - x1, y2 - y1
    mid = sc.mark(type="riseRun", **{"from": (x1, y1), "to": (x2, y2)})
    across = "right" if run > 0 else "left"
    sc.frame(f"Run: $x$ goes from ${t(x1)}$ to ${t(x2)}$, that's ${t(abs(run))}$ {across}.", show + [mid])
    up = "up" if rise > 0 else "down" if rise < 0 else "not at all"
    sc.frame(f"Rise: $y$ goes {up} from ${t(y1)}$ to ${t(y2)}$, a change of ${t(rise)}$. {close}", show + [mid])
    return mid


def slope_scene(m: F, b: F, sc: Scene, lid: str, show: list[str]) -> str:
    """Rise/run on an existing line, starting at its y-intercept."""
    run = F(m.denominator) if m.denominator != 1 else F(1)
    a, c = (F(0), b), (run, b + m * run)
    p0 = sc.point(*a)
    mid = sc.mark(type="riseRun", **{"from": a, "to": c})
    sc.frame(f"Start on the line at {pt(*a)} and go ${t(run)}$ across.", show + [lid, p0, mid])
    ud = "up" if m > 0 else "down"
    sc.frame(f"It goes {ud} ${t(abs(m * run))}$ for every ${t(run)}$ across: slope $\\frac{{{t(m * run)}}}{{{t(run)}}} = {t(m)}$." if run != 1 else f"It goes {ud} ${t(abs(m))}$ for each $1$ across: slope ${t(m)}$.", show + [lid, p0, mid])
    sc.ask = {"what": "slope", "of": mid}
    return mid


# ---------- the cases ----------

def answer_number(step) -> F | None:
    a = step.get("answer") or {}
    if a.get("kind") != "number":
        return None
    try:
        return F(a["value"].strip())
    except (ValueError, ZeroDivisionError):
        return None


def correct_choice(step) -> str | None:
    for c in step.get("choices") or []:
        if c.get("isCorrect"):
            return c["text"]
    return None


def numeric(step, skill, lines, points, given, numbers, v: F) -> Scene | None:
    p = step["prompt"]
    lo = p.lower()
    full = [q for q in points if None not in q]

    # A line given by a point and a slope, or by two points.
    if not lines:
        sm = SLOPE_RE.search(p)
        if sm and len(full) == 1 and "parallel" not in lo and "perpendicular" not in lo:
            m = fr(parse_side(sm.group(1)))
            (x0, y0), = full
            lines = [{"m": m, "b": y0 - m * x0, "tex": None, "ind": "x", "dep": "y"}]
        elif len(full) == 2 and full[0][0] != full[1][0] and ("intercept" in lo or "when $x" in lo) and skill != "slope":
            (x1, y1), (x2, y2) = full
            m = (y2 - y1) / (x2 - x1)
            lines = [{"m": m, "b": y1 - m * x1, "tex": None, "ind": "x", "dep": "y"}]

    if not lines:
        return points_only(p, lo, full, v)

    axes = (lines[0]["ind"], lines[0]["dep"])
    X, Y = axes
    sc = Scene(axes)
    show = []
    given_pts = []
    for q in full:
        given_pts.append(sc.point(*q))

    if len(lines) == 2:
        a, b = lines
        l0, l1 = sc.line(a["m"], a["b"], a["tex"]), sc.line(b["m"], b["b"], b["tex"])
        sc.frame(f"Draw $ {a['tex']} $.", [l0])
        sc.frame(f"Draw $ {b['tex']} $.", [l0, l1])
        if a["m"] == b["m"]:
            if v != 0 or a["b"] == b["b"]:
                return None
            sc.frame(f"Same slope ${t(a['m'])}$ but different intercepts: the lines are parallel and never cross. $0$ solutions.", [l0, l1])
            sc.ask = {"what": "crossings", "of": None}
            return sc
        x = (b["b"] - a["b"]) / (a["m"] - b["m"])
        y = a["m"] * x + a["b"]
        pc = sc.point(x, y)
        which = "y" if f"${Y}$-coordinate" in p or "y-coordinate" in lo else "x"
        if (x if which == "x" else y) != v:
            return None
        sc.frame(f"They cross at {pt(x, y)}, the point on both lines. So ${X if which == 'x' else Y} = {t(v)}$.", [l0, l1, pc], pc)
        sc.ask = {"what": which, "of": pc}
        return sc

    (ln,) = lines[:1]
    m, b = ln["m"], ln["b"]
    lid = sc.line(m, b, ln["tex"])
    eq = ln["tex"] or line_tex(m, b, X, Y)

    if "parallel" in lo or "perpendicular" in lo:
        perp = "perpendicular" in lo
        if perp and m == 0:
            return None
        m2 = -1 / m if perp else m
        rel = (f"Perpendicular slopes multiply to $-1$: ${t(m)} \\times {pa(m2)} = -1$." if perp
               else f"Parallel lines have the same slope, ${t(m)}$.")
        sc.frame(f"Draw $ {eq} $. Its slope is ${t(m)}$.", [lid])
        if full:
            (x0, y0), = full[:1]
            b2 = y0 - m2 * x0
            l2 = sc.line(m2, b2, dashed=True)
            sc.frame(f"{rel} Through {pt(x0, y0)}: $ {line_tex(m2, b2)} $.", [lid, given_pts[0], l2])
            if "intercept" in lo and b2 == v:
                yi = sc.point(0, b2)
                sc.frame(f"It crosses the $y$-axis at {pt(0, b2)}.", [lid, given_pts[0], l2, yi], yi)
                sc.ask = {"what": "y", "of": yi}
                return sc
            return None
        if m2 != v:
            return None
        l2 = sc.line(m2, 0, dashed=True)
        sc.frame(f"{rel} So the slope is ${t(m2)}$.", [lid, l2])
        sc.ask = {"what": "lineSlope", "of": l2, "rel": "perpendicular" if perp else "parallel", "to": lid}
        return sc

    sc.frame(f"Draw $ {eq} $." if ln["tex"] else f"The line through {pt(*full[0])} with slope ${t(m)}$." if full else f"Draw $ {eq} $.", [lid] + given_pts)
    show = [lid] + given_pts
    root = -b / m if m else None
    xint = root is not None and root == v and ("x-intercept" in lo or f"${X}$-intercept" in p or "x-axis" in lo or "empty" in lo or "gone" in lo or f"${Y} = 0$" in p)
    yint = b == v and ("y-intercept" in lo or f"${Y}$-intercept" in p or "for $0$" in p)

    if "slope" in lo and m == v and not yint:
        slope_scene(m, b, sc, lid, show)
        return sc
    if xint:
        q = sc.point(root, 0)
        sc.frame(f"It crosses the ${X}$-axis where ${Y} = 0$: at {pt(root, 0)}.", show + [q], q)
        sc.ask = {"what": "x", "of": q}
        return sc
    if yint:
        q = sc.point(0, b)
        sc.frame(f"It crosses the ${Y}$-axis where ${X} = 0$: at {pt(0, b)}.", show + [q], q)
        sc.ask = {"what": "y", "of": q}
        return sc

    # The value at a given x, or the x that gives a value.
    xs = []
    if X in given:
        xs.append(given[X])
    xs += [q[0] for q in points if q[0] is not None and q[1] is None]
    xs += [q[0] for q in full if m * q[0] + b == v and q not in [(F(0), b)]]
    xs += numbers
    for a in xs:
        if m * a + b == v:
            q = sc.point(a, v)
            sc.frame(f"Go up from ${X} = {t(a)}$ to the line: ${Y} = {t(v)}$, the point {pt(a, v)}.", show + [q], q)
            sc.ask = {"what": "y", "of": q}
            return sc
    ys = [q[1] for q in points if q[1] is not None and q[0] is None]
    if Y in given:
        ys.append(given[Y])
    for c in ys:
        if m and (c - b) / m == v:
            q = sc.point(v, c)
            sc.frame(f"Go across from ${Y} = {t(c)}$ to the line: ${X} = {t(v)}$, the point {pt(v, c)}.", show + [q], q)
            sc.ask = {"what": "x", "of": q}
            return sc
    if b == v and "intercept" in lo:
        q = sc.point(0, b)
        sc.frame(f"It crosses the ${Y}$-axis at {pt(0, b)}.", show + [q], q)
        sc.ask = {"what": "y", "of": q}
        return sc
    return None


def points_only(p: str, lo: str, full, v: F) -> Scene | None:
    sc = Scene()
    ids = [sc.point(*q) for q in full]
    sc.question = True
    if len(full) == 2:
        (x1, y1), (x2, y2) = full
        if "slope" in lo and x1 != x2:
            sc.frame("Plot the two points.", ids)
            m = (y2 - y1) / (x2 - x1)
            mid = rise_run(sc, full[0], full[1], ids, f"Slope $= \\frac{{\\text{{rise}}}}{{\\text{{run}}}} = \\frac{{{t(y2 - y1)}}}{{{t(x2 - x1)}}} = {t(m)}$.")
            sc.ask = {"what": "slope", "of": mid}
            return sc if m == v else None
        if "midpoint" in lo:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            which = "y" if "$y$-coordinate" in p else "x"
            if (mx if which == "x" else my) != v:
                return None
            sc.frame("Plot the two points.", ids)
            q = sc.point(mx, my)
            mid = sc.mark(type="segment", **{"from": full[0], "to": full[1]})
            sc.frame(f"The midpoint is halfway: average the coordinates to get {pt(mx, my)}.", ids + [mid, q], q)
            sc.ask = {"what": which, "of": q}
            return sc
        if x1 == x2 or y1 == y2:
            d = abs(y2 - y1) if x1 == x2 else abs(x2 - x1)
            if d != v:
                return None
            sc.frame("Plot the two points.", ids)
            mid = sc.mark(type="segment", **{"from": full[0], "to": full[1]})
            axis, a, b = ("y", y1, y2) if x1 == x2 else ("x", x1, x2)
            sc.frame(f"Only ${axis}$ changes: from ${t(a)}$ to ${t(b)}$ is ${t(d)}$ units.", ids + [mid])
            sc.ask = {"what": "length", "of": mid}
            return sc
    if len(full) == 4:
        sc.frame("Plot the four corners.", ids)
        mid = sc.mark(type="polygon", pts=list(full))
        w = max(q[0] for q in full) - min(q[0] for q in full)
        h = max(q[1] for q in full) - min(q[1] for q in full)
        if w * h != v or area(full) != v:
            return None
        sc.frame(f"It's ${t(w)}$ wide and ${t(h)}$ tall: area ${t(w)} \\times {t(h)} = {t(w * h)}$.", ids + [mid])
        sc.ask = {"what": "area", "of": mid}
        return sc
    if len(full) == 1:
        (x, y), = full
        if "reflect" in lo:
            over_x = "x$-axis" in p or "x-axis" in lo
            rx, ry = (x, -y) if over_x else (-x, y)
            which = "y" if "$y$-coordinate" in p else "x"
            if (rx if which == "x" else ry) != v:
                return None
            sc.frame("Plot the point.", ids)
            q = sc.point(rx, ry)
            mid = sc.mark(type="segment", **{"from": (x, y), "to": (rx, ry)})
            what = "$y$ changes sign" if over_x else "$x$ changes sign"
            sc.frame(f"Flip it across the {'$x$' if over_x else '$y$'}-axis: {what}, giving {pt(rx, ry)}.", ids + [mid, q], q)
            sc.ask = {"what": which, "of": q}
            return sc
        if "quadrant" in lo:
            walk(sc, x, y, ids)
            if quadrant(x, y) != v:
                return None
            names = {1: "top right", 2: "top left", 3: "bottom left", 4: "bottom right"}
            sc.frames[-1]["note"] += f" That's quadrant ${quadrant(x, y)}$, the {names[quadrant(x, y)]}."
            sc.ask = {"what": "quadrant", "of": ids[0]}
            return sc
    return None


def area(pts) -> F:
    n = len(pts)
    return abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))) / 2


def quadrant(x: F, y: F) -> int | None:
    if x == 0 or y == 0:
        return None
    return 1 if x > 0 and y > 0 else 2 if y > 0 else 3 if x < 0 else 4


def walk(sc: Scene, x: F, y: F, ids: list[str]):
    """Origin -> across -> up/down to the point, two frames."""
    sc.frame("Start at the origin, $(0, 0)$.", [])
    mid = sc.mark(type="walk", to=(x, y))
    lr = "right" if x > 0 else "left"
    ud = "up" if y > 0 else "down"
    across = f"Go ${t(abs(x))}$ {lr}" if x else "Don't move across"
    up = f"then ${t(abs(y))}$ {ud}" if y else "and don't move up or down"
    sc.frame(f"{across}, {up}: you're at {pt(x, y)}.", [mid] + ids, ids[0] if ids else None)


def expression(step, lines, points) -> Scene | None:
    try:
        e = sp.sympify(step["answer"]["sympy"] or step["answer"]["value"])
    except (sp.SympifyError, TypeError):
        return None
    x = sp.Symbol("x")
    if not isinstance(e, sp.Expr) or e.free_symbols != {x}:
        return None
    poly = sp.Poly(sp.expand(e), x)
    if poly.degree() != 1:
        return None
    m, b = fr(poly.coeff_monomial(x)), fr(poly.coeff_monomial(1))
    sc = Scene()
    shown = []
    for ln in lines:
        if (ln["ind"], ln["dep"]) != ("x", "y") or (ln["m"] == m and ln["b"] == b):
            continue
        shown.append(sc.line(ln["m"], ln["b"], ln["tex"], dashed=True))
    full = [q for q in points if None not in q]
    shown += [sc.point(*q) for q in full]
    p0 = sc.point(0, b)
    run = F(m.denominator)
    p1 = sc.point(run, b + m * run)
    first = "Start at the $y$-intercept" if not shown else "The answer line starts at its $y$-intercept"
    sc.frame(f"{first}: {pt(0, b)}.", shown + [p0], p0)
    mid = sc.mark(type="riseRun", **{"from": (F(0), b), "to": (run, b + m * run)})
    ud = "up" if m > 0 else "down"
    step_txt = f"go ${t(run)}$ right and ${t(abs(m * run))}$ {ud}" if m else "stay level"
    sc.frame(f"Slope ${t(m)}$: from there, {step_txt}.", shown + [p0, mid, p1])
    lid = sc.line(m, b)
    sc.frame(f"Join them: $ {line_tex(m, b)} $.", shown + [p0, p1, lid], None)
    sc.ask = {"what": "line", "of": lid}
    if shown and not lines:
        # The prompt's points must sit on the answer line.
        if any(m * q[0] + b != q[1] for q in full):
            return None
    return sc


def true_false(step, lines, points) -> Scene | None:
    full = [q for q in points if None not in q]
    choice = correct_choice(step)
    if not lines or len(full) != 1 or choice not in ("True", "False"):
        return None
    sc = Scene((lines[0]["ind"], lines[0]["dep"]))
    ids = [sc.line(ln["m"], ln["b"], ln["tex"]) for ln in lines]
    (x, y), = full
    sc.frame(" ".join(f"Draw $ {ln['tex']} $." for ln in lines), ids)
    q = sc.point(x, y)
    on = [ln["m"] * x + ln["b"] == y for ln in lines]
    if len(lines) == 1:
        val = lines[0]["m"] * x + lines[0]["b"]
        at = t(val)
        verdict = "the point is on it" if on[0] else f"the point misses it by ${t(abs(val - y))}$"
        note = f"Plot {pt(x, y)}. At $x = {t(x)}$ the line is at $y = {at}$, so {verdict}."
    else:
        gives = " and ".join(f"$ {ln['tex']} $ gives ${t(ln['m'] * x + ln['b'])}$" for ln in lines)
        verdict = "Both match, so it's a solution." if all(on) else "They don't both match, so it's not a solution."
        note = f"Plot {pt(x, y)}. At $x = {t(x)}$: {gives}. {verdict}"
    sc.frame(note, ids + [q], q)
    sc.ask = {"what": "on", "of": q}
    if all(on) != (choice == "True"):
        return None
    return sc


def multiple_choice(step, skill, lines, points) -> Scene | None:
    choice = correct_choice(step) or ""
    cpts = [q for q in (tuple(None if g == "k" else F(g) for g in mm.groups()) for seg in segments(choice) for mm in POINT_RE.finditer(seg)) if None not in q]
    full = [q for q in points if None not in q]
    if lines and len(cpts) == 1:
        sc = Scene((lines[0]["ind"], lines[0]["dep"]))
        ids = [sc.line(ln["m"], ln["b"], ln["tex"]) for ln in lines]
        sc.frame(" ".join(f"Draw $ {ln['tex']} $." for ln in lines), ids)
        (x, y), = cpts
        if not all(ln["m"] * x + ln["b"] == y for ln in lines):
            return None
        q = sc.point(x, y)
        where = "on the line" if len(lines) == 1 else "where the lines cross"
        sc.frame(f"{pt(x, y)} is {where}.", ids + [q], q)
        sc.ask = {"what": "on", "of": q}
        return sc
    if len(lines) == 2 and not full:
        a, b = lines
        sc = Scene()
        ids = [sc.line(a["m"], a["b"], a["tex"]), sc.line(b["m"], b["b"], b["tex"])]
        sc.frame(f"Draw $ {a['tex']} $.", ids[:1])
        if a["m"] == b["m"]:
            note = "Same slope, different intercepts: parallel, so they never cross." if a["b"] != b["b"] else "It's the same line twice."
        elif a["m"] * b["m"] == -1:
            note = f"Slopes ${t(a['m'])}$ and ${t(b['m'])}$ multiply to $-1$: perpendicular, a right angle."
        else:
            note = f"Slopes ${t(a['m'])}$ and ${t(b['m'])}$: they cross once."
        sc.frame(f"Draw $ {b['tex']} $. {note}", ids)
        return sc
    if skill == "coordinate-plane":
        target = full if len(full) == 1 else cpts if len(cpts) == 1 and not full else []
        if len(target) == 1:
            (x, y), = target
            sc = Scene()
            ids = [sc.point(x, y)]
            walk(sc, x, y, ids)
            sc.ask = {"what": "walk", "of": "m0"}
            return sc
    return None


def derive(step: dict, skill_id: str) -> dict | None:
    if skill_id not in GRAPH_SKILLS or step.get("type") == "explainer":
        return None
    try:
        lines, points, given, numbers = read(step.get("prompt", ""))
        typ = step.get("type")
        sc = None
        if typ == "numericInput":
            v = answer_number(step)
            if v is not None:
                sc = numeric(step, skill_id, lines, points, given, numbers, v)
        elif typ == "expressionInput":
            sc = expression(step, lines, points)
        elif typ == "trueFalse":
            sc = true_false(step, lines, points)
        elif typ == "multipleChoice":
            sc = multiple_choice(step, skill_id, lines, points)
        return sc.out() if sc else None
    except (NoGraph, ZeroDivisionError, ValueError, TypeError):
        return None


# ---------- check ----------

def _num(v) -> F:
    return F(str(v))


def check(step: dict) -> list[str]:
    """Re-derive the claim from the scene's own numbers and compare with the answer."""
    v = step["visual"]["params"]
    sid = step["id"]
    errs: list[str] = []
    lines = {f"l{i}": (_num(ln["m"]), _num(ln["b"])) for i, ln in enumerate(v["lines"])}
    points = {f"p{i}": (_num(p["x"]), _num(p["y"])) for i, p in enumerate(v["points"])}
    marks = {f"m{i}": mk for i, mk in enumerate(v["marks"])}
    ids = set(lines) | set(points) | set(marks)
    for f in v["frames"]:
        if any(x not in ids for x in f["show"]) or (f["focus"] and f["focus"] not in f["show"]):
            errs.append(f"{sid}: graph frame shows an unknown id")
    (x0, x1), (y0, y1) = v["view"]["x"], v["view"]["y"]
    for x, y in points.values():
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            errs.append(f"{sid}: point ({x}, {y}) is off the graph")
    for mk in v["marks"]:
        if mk["type"] == "riseRun":
            a, b = [tuple(_num(c) for c in mk[k]) for k in ("from", "to")]
            for ln in lines.values():
                on_a = ln[0] * a[0] + ln[1] == a[1]
                on_b = ln[0] * b[0] + ln[1] == b[1]
                if on_a != on_b:
                    errs.append(f"{sid}: slope triangle leaves its line")
    ask, of = v["ask"]["what"], v["ask"]["of"]
    a = step["answer"]
    last = v["frames"][-1]["show"] if v["frames"] else []
    try:
        if ask in ("x", "y", "slope", "length", "area", "lineSlope", "quadrant", "crossings"):
            want = F(a["value"].strip())
            if ask in ("x", "y"):
                got = points[of][0 if ask == "x" else 1]
            elif ask == "quadrant":
                got = F(quadrant(*points[of]) or 0)
            elif ask == "slope":
                (fx, fy), (tx, ty) = [tuple(_num(c) for c in marks[of][k]) for k in ("from", "to")]
                got = (ty - fy) / (tx - fx)
            elif ask == "length":
                (fx, fy), (tx, ty) = [tuple(_num(c) for c in marks[of][k]) for k in ("from", "to")]
                got = abs(tx - fx) + abs(ty - fy)
            elif ask == "area":
                got = area([tuple(_num(c) for c in q) for q in marks[of]["pts"]])
            elif ask == "lineSlope":
                got = lines[of][0]
                m1 = lines[v["ask"]["to"]][0]
                ok = got == m1 if v["ask"]["rel"] == "parallel" else got * m1 == -1
                if not ok:
                    errs.append(f"{sid}: graph lines aren't {v['ask']['rel']}")
            else:  # crossings
                ls = [lines[i] for i in last if i in lines]
                got = F(0) if len(ls) == 2 and ls[0][0] == ls[1][0] and ls[0][1] != ls[1][1] else F(1)
            if got != want:
                errs.append(f"{sid}: graph points at {got}, answer is {want}")
        elif ask == "line":
            m, b = lines[of]
            x = sp.Symbol("x")
            if sp.simplify(sp.sympify(a["value"]) - (sp.Rational(m.numerator, m.denominator) * x + sp.Rational(b.numerator, b.denominator))) != 0:
                errs.append(f"{sid}: graph line isn't the answer")
        elif ask == "on":
            px, py = points[of]
            on = all(lines[i][0] * px + lines[i][1] == py for i in last if i in lines)
            choice = None
            for i, c in enumerate(step.get("choices") or []):
                if str(i) == a["value"]:
                    choice = c["text"]
            if step["type"] == "trueFalse" and on != (choice == "True"):
                errs.append(f"{sid}: graph says {'on' if on else 'off'} the line, answer says {choice}")
            if step["type"] == "multipleChoice" and not on:
                errs.append(f"{sid}: the marked choice isn't on the lines")
        elif ask == "walk":
            to = tuple(_num(c) for c in marks[of]["to"])
            if to not in points.values():
                errs.append(f"{sid}: walk doesn't end on the point")
    except (KeyError, ValueError, ZeroDivisionError) as exc:
        errs.append(f"{sid}: graph can't be checked ({exc})")
    return errs
