"""Curve pictures for the function and quadratic skills.

A step asks for one by putting a "plot" in its widget params (Lesson.num/expr/mc(plot=...)):

  f, tex        the curve, in SymPy syntax and TeX ("(x - 3)**2 - 4", "y = (x - 3)^2 - 4")
  from, to      ends of the drawn piece, or absent for the whole curve
  base, by      for ask "moved": the original curve (dashed) and its shift [right, up]
  show          True when the question itself shows the curve
  hideTex       don't name the curve until the last frame
  ask           what the picture answers:
                  value (at)       the height at x = at
                  input (height)   an x where the curve has that height
                  domain, range    multiple choice: the shadow on an axis
                  vertexX, vertexY the turning point
                  zeros            an x-axis crossing; count: how many there are
                  moved            the equation of the shifted curve

The step never states the answer to the picture: scene() works it out from f, and check()
re-derives it from the drawn scene and compares it with the step's verified answer.
"""
from __future__ import annotations

import json

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr

from graphs import F, NoGraph, Scene, fr, t

x = sp.Symbol("x")


def spec(step: dict) -> dict | None:
    try:
        return json.loads((step.get("widget") or {}).get("params") or "{}").get("plot")
    except (json.JSONDecodeError, AttributeError):
        return None


def _turns(f: sp.Expr, lo, hi) -> list[sp.Expr]:
    """x-values where the curve turns inside (lo, hi)."""
    if not sp.Poly(f, x).degree() >= 2 if f.is_polynomial(x) else True:
        return []
    out = [r for r in sp.solve(sp.diff(f, x), x) if r.is_real]
    return [r for r in out if (lo is None or r > lo) and (hi is None or r < hi)]


def extent(f: sp.Expr, lo, hi) -> tuple:
    """(lowest, highest) height on [lo, hi]; None where the curve goes on for ever."""
    ends = [None if e is None else f.subs(x, e) for e in (lo, hi)]
    known = [e for e in ends if e is not None] + [f.subs(x, r) for r in _turns(f, lo, hi)]
    low, high = min(known, default=None), max(known, default=None)
    for e, side in ((lo, -sp.oo), (hi, sp.oo)):
        if e is None:
            lim = sp.limit(f, x, side)
            low, high = (None if lim == -sp.oo else low), (None if lim == sp.oo else high)
    return low, high


def zeros(f: sp.Expr) -> list[sp.Expr]:
    return sorted((r for r in sp.solve(f, x) if r.is_real), key=float)


def curve(sc: Scene, expr: str, tex: str, lo=None, hi=None, dashed=False) -> str:
    sc.curves.append({"expr": expr, "tex": tex, "dashed": dashed,
                      "from": None if lo is None else str(lo), "to": None if hi is None else str(hi)})
    return f"c{len(sc.curves) - 1}"


def _between(lo, hi, v: str) -> str:
    if lo is None and hi is None:
        return "every number"
    if lo is None:
        return f"${v} \\le {t(fr(hi))}$"
    if hi is None:
        return f"${v} \\ge {t(fr(lo))}$"
    return f"${t(fr(lo))} \\le {v} \\le {t(fr(hi))}$"


def scene(p: dict, answer: str) -> dict:
    f = parse_expr(p["f"])
    lo, hi = (None if p.get(k) is None else sp.nsimplify(p[k]) for k in ("from", "to"))
    ask = p["ask"]
    sc = Scene()
    sc.question = bool(p.get("show"))
    c = curve(sc, p["f"], p["tex"], lo, hi)
    if p.get("hideTex"):  # naming the curve would give the answer away
        sc.curves[0]["reveal"] = True
    turn = _turns(f, lo, hi)
    look = [(r, f.subs(x, r)) for r in turn]
    ends = [sc.point(e, f.subs(x, e), "") for e in (lo, hi) if e is not None]
    base = [c, *ends]
    if not ends:
        mid = turn[0] if turn else sp.Integer(0)
        look += [(mid + d, f.subs(x, mid + d)) for d in (-2, 2)]
    sc.ask = {"what": f"curve:{ask}", "of": None}

    if ask == "value":
        a = sp.nsimplify(p["at"])
        v = f.subs(x, a)
        sc.frame(f"This is $ {p['tex']} $.", base)
        m = sc.mark(type="segment", **{"from": (fr(a), F(0)), "to": (fr(a), fr(v))})
        pt = sc.point(a, v)
        way = "up" if v > 0 else "down"
        sc.frame(f"Find $x = {t(fr(a))}$ on the $x$-axis" + (f", then go {way} to the curve." if v != 0 else ". The curve is right there."), [*base, m])
        sc.frame(f"The height there is ${t(fr(v))}$. That's the output.", [*base, m, pt], pt)
        sc.ask["of"] = pt
    elif ask == "input":
        h = sp.nsimplify(p["height"])
        sols = [r for r in zeros(f - h) if (lo is None or r >= lo) and (hi is None or r <= hi)]
        sc.frame(f"This is $ {p['tex']} $.", base)
        ln = sc.line(0, h, f"y = {t(fr(h))}", dashed=True)
        sc.frame(f"The output is the height, so look along height ${t(fr(h))}$.", [*base, ln])
        pts = [sc.point(r, h) for r in sols]
        hit = next(q for q, r in zip(pts, sols, strict=True) if sp.simplify(r - parse_expr(answer)) == 0)
        sc.frame("The curve has that height at " + " and ".join(f"$x = {t(fr(r))}$" for r in sols) + ".", [*base, ln, *pts], hit)
        sc.ask["of"] = hit
    elif ask in ("domain", "range"):
        low, high = (lo, hi) if ask == "domain" else extent(f, lo, hi)
        sc.frame(f"This is $ {p['tex']} $." if not p.get("hideTex") else "Here's the graph.", base)
        far = lambda v, d: fr(v) if v is not None else F(d)  # noqa: E731
        q = 5
        if ask == "domain":
            m = sc.mark(type="segment", **{"from": (far(low, -q), F(0)), "to": (far(high, q), F(0))})
            sc.frame("Domain: which $x$'s are used? Press the curve flat onto the $x$-axis and look at its shadow.", [*base, m])
            sc.frame(f"The shadow covers {_between(low, high, 'x')}.", [*base, m])
        else:
            tops = [float(b) for _, b in look] + [0.0]
            m = sc.mark(type="segment", **{"from": (F(0), far(low, int(min(tops)) - 1)), "to": (F(0), far(high, int(max(tops)) + 1))})
            pts = [sc.point(a, b) for a, b in look[:len(turn)]]
            sc.frame("Range: which heights are reached? Press the curve onto the $y$-axis and look at its shadow.", [*base, m, *pts])
            sc.frame(f"The shadow covers {_between(low, high, 'y')}.", [*base, m, *pts])
        sc.ask["of"] = m
    elif ask in ("vertexX", "vertexY"):
        if len(turn) != 1:
            raise NoGraph("needs one turning point")
        h, k = turn[0], f.subs(x, turn[0])
        zs = zeros(f)
        up = sp.diff(f, x, 2) > 0
        sc.frame(f"This is $ {p['tex']} $. It opens {'up' if up else 'down'}, so the vertex is the {'lowest' if up else 'highest'} point.", base)
        extra: list[str] = []
        if len(zs) == 2 and all(z.is_rational for z in zs):
            extra = [sc.point(z, 0, "") for z in zs]
            sc.frame(f"It crosses the $x$-axis at ${t(fr(zs[0]))}$ and ${t(fr(zs[1]))}$. A parabola is symmetric, so the vertex is halfway: $x = {t(fr(h))}$.", [*base, *extra])
        else:
            sc.frame(f"The two halves mirror each other across $x = {t(fr(h))}$.", base)
        m = sc.mark(type="segment", **{"from": (fr(h), F(0)), "to": (fr(h), fr(k))}) if k != 0 else None
        pt = sc.point(h, k)
        sc.frame(f"Put $x = {t(fr(h))}$ into the equation to get the height, ${t(fr(k))}$. The vertex is $({t(fr(h))}, {t(fr(k))})$.",
                 [*base, *extra, *([m] if m else []), pt], pt)
        sc.ask["of"] = pt
    elif ask == "zeros":
        zs = zeros(f)
        sc.frame(f"Solving means asking where $ {p['tex']} $ has height $0$.", base)
        pts = [sc.point(z, 0) for z in zs]
        hit = next(q for q, r in zip(pts, zs, strict=True) if sp.simplify(r - parse_expr(answer)) == 0)
        sc.frame("Height $0$ is the $x$-axis. It crosses at " + " and ".join(f"$x = {t(fr(r))}$" for r in zs) + ".", [*base, *pts], hit)
        sc.ask["of"] = hit
    elif ask == "count":
        n = len(zeros(f))
        sc.frame(f"This is $ {p['tex']} $.", base)
        pts = [sc.point(z, 0) for z in zeros(f) if z.is_rational]
        say = {0: "It never reaches the $x$-axis, so there are no real solutions.", 1: "It just touches the $x$-axis, so there's one solution.",
               2: "It crosses the $x$-axis twice, so there are two solutions."}[n]
        sc.frame(f"Real solutions are where it meets the $x$-axis. {say}", [*base, *pts])
    elif ask == "moved":
        g = parse_expr(p["base"])
        r, u = p["by"]
        if sp.simplify(g.subs(x, x - r) + u - f) != 0:
            raise NoGraph("f isn't base moved by that much")
        old = curve(sc, p["base"], p["baseTex"], dashed=True)
        a = sp.Integer(p.get("track", 0))
        b = g.subs(x, a)
        p0, p1 = sc.point(a, b), sc.point(a + r, b + u)
        look += [(a - 2, g.subs(x, a - 2)), (a + 2, g.subs(x, a + 2))]
        sc.frame("The dashed curve is the original. The solid one has moved.", [old, c])
        legs = [((a, b), (a + r, b))] if r else []
        legs += [((a + r, b), (a + r, b + u))] if u else []
        path = [sc.mark(type="segment", **{"from": tuple(map(fr, s)), "to": tuple(map(fr, e))}) for s, e in legs]
        moves = [f"${abs(r)}$ {'right' if r > 0 else 'left'}"] if r else []
        moves += [f"${abs(u)}$ {'up' if u > 0 else 'down'}"] if u else []
        sc.frame(f"Follow one point: it moved {' and '.join(moves)}.", [old, c, p0, *path, p1], p1)
        why = [f"{'Right' if r > 0 else 'Left'} ${abs(r)}$ means replace $x$ with $(x {'-' if r > 0 else '+'} {abs(r)})$"] if r else []
        why += [f"{'up' if u > 0 else 'down'} ${abs(u)}$ means {'add' if u > 0 else 'subtract'} ${abs(u)}$ at the end"] if u else []
        line = " and ".join(why)
        sc.frame(f"{line[0].upper()}{line[1:]}: $ {p['tex']} $.", [old, c, p0, *path, p1], p1)
        sc.ask["of"] = c
    else:
        raise NoGraph(f"unknown ask {ask}")
    out = sc.out(extra=[(fr(sp.nsimplify(a)), fr(sp.nsimplify(b))) for a, b in look if sp.nsimplify(b).is_rational])
    out["params"]["question"] = sc.question
    return out


def derive(step: dict) -> dict | None:
    p = spec(step)
    return scene(p, step["answer"]["value"]) if p else None


def check(step: dict) -> list[str]:
    """Re-derive the claim from the drawn curve and compare it with the step's answer."""
    from widgets import inequality_set  # local import: widgets is only needed for intervals

    sid, v, p = step["id"], step["visual"]["params"], spec(step) or {}
    errs: list[str] = []
    ids = {f"{k}{i}" for k, name in (("l", "lines"), ("p", "points"), ("m", "marks"), ("c", "curves")) for i in range(len(v.get(name, [])))}
    for fr_ in v["frames"]:
        if any(i not in ids for i in fr_["show"]) or (fr_["focus"] and fr_["focus"] not in fr_["show"]):
            errs.append(f"{sid}: graph frame shows an unknown id")
    fs = [parse_expr(c["expr"]) for c in v["curves"]]
    f = fs[0]
    ends = [None if v["curves"][0][k] is None else sp.nsimplify(v["curves"][0][k]) for k in ("from", "to")]
    pts = [(sp.nsimplify(q["x"]), sp.nsimplify(q["y"])) for q in v["points"]]
    ask, of = v["ask"]["what"].split(":")[1], v["ask"]["of"]
    for a, b in pts:
        on = any(sp.simplify(g.subs(x, a) - b) == 0 for g in fs) or (ask in ("vertexX", "vertexY", "zeros", "count") and b == 0 and f.subs(x, a) == 0)
        if not on:
            errs.append(f"{sid}: point ({a}, {b}) isn't on a curve")
        if not (v["view"]["x"][0] <= a <= v["view"]["x"][1] and v["view"]["y"][0] <= b <= v["view"]["y"][1]):
            errs.append(f"{sid}: point ({a}, {b}) is off the graph")
    ans = step["answer"]["value"]
    if step["type"] in ("multipleChoice", "trueFalse"):
        ans = step["choices"][int(ans)]["text"].strip().strip("$")
        ans = ans.replace("\\le", "<=").replace("\\ge", ">=")
    try:
        if ask in ("value", "vertexY", "input", "zeros", "vertexX"):
            got = pts[int(of[1:])][0 if ask in ("input", "zeros", "vertexX") else 1]
            if ask in ("vertexX", "vertexY") and sp.diff(f, x).subs(x, pts[int(of[1:])][0]) != 0:
                errs.append(f"{sid}: the marked vertex isn't a turning point")
            if ask == "zeros" and f.subs(x, got) != 0:
                errs.append(f"{sid}: the marked crossing isn't on the axis")
            ok = sp.simplify(got - parse_expr(ans)) == 0
        elif ask == "count":
            ok = len(zeros(f)) == int(ans)
        elif ask in ("domain", "range"):
            low, high = ends if ask == "domain" else extent(f, *ends)
            want = sp.Interval(-sp.oo if low is None else low, sp.oo if high is None else high)
            var = sp.Symbol("x" if ask == "domain" else "y")
            ok = (want == sp.S.Reals) if ans.lower().startswith(("every", "all")) else inequality_set(ans, var, parse_expr) == want
        else:  # moved
            text = ans.split("=")[-1]
            if step["type"] == "multipleChoice":
                from verify import parse, strip_math

                got = parse(strip_math(f"${text}$"))
            else:
                got = parse_expr(text)
            ok = sp.simplify(got - f) == 0 and len(fs) == 2
        if not ok:
            errs.append(f"{sid}: the picture ({v['curves'][0]['expr']}, {ask}) doesn't match the answer {ans}")
    except (ValueError, TypeError, IndexError, SyntaxError) as exc:
        errs.append(f"{sid}: curve picture can't be checked ({exc})")
    return errs
