"""Review-problem templates for Algebra 2, units 4-5 (functions, quadratics).
Imported by pools_src.py. Keys are built from the problem's own numbers and re-checked by
SymPy in verify.py against an expression that isn't the key.
"""
from __future__ import annotations

from fractions import Fraction as F
from math import isqrt

from pools_a2 import bi, quad, squad
from pools_more import nz, poly
from quad_steps import root


def sgn(k: int) -> str:
    """ " + 3" or " - 3", empty for 0."""
    return "" if k == 0 else f" {'+' if k > 0 else '-'} {abs(k)}"


def vf(h: int, k: int) -> str:
    """TeX for (x - h)^2 + k."""
    return (f"{bi(1, -h)}^2" if h else "x^2") + sgn(k)


def svf(h: int, k: int) -> str:
    return (f"(x{sgn(-h)})**2" if h else "x**2") + sgn(k)


def surd(k: int) -> bool:
    """A root that can't be simplified, so the answer has one natural shape."""
    return k > 1 and all(k % (d * d) for d in range(2, isqrt(k) + 1))


# ======================= Functions =======================

def fn_notation(p, r, level):
    s = "function-notation"
    a, b, k = r.randint(2, 7), nz(r, -9, 9), r.randint(2, 9)
    rule = poly((a, "x"), (b, ""))
    if level == 1:
        return p.num(s, 1, f"$f(x) = {rule}$. Find $f({k})$.", a * k + b, f"{a}*{k}{sgn(b)}",
                     [(a * (k + b), "Multiply before you add or subtract."), (F(k - b, a), f"That's the input that gives ${k}$. Here ${k}$ is the input.")],
                     [f"Replace $x$ with ${k}$.", f"${a} \\cdot {k}{sgn(b)}$."], f"${a} \\cdot {k}{sgn(b)} = {a * k + b}$.")
    if level == 2:
        m = r.randint(2, 7)
        return p.num(s, 2, f"$g(x) = x^2{sgn(b)}$. Find $g(-{m})$.", m * m + b, f"(-{m})**2{sgn(b)}",
                     [(-m * m + b, f"$(-{m})^2$ is positive."), (-2 * m + b, f"Squaring is ${m} \\cdot {m}$, not $2 \\cdot {m}$.")],
                     [f"Put it in with brackets: $(-{m})^2{sgn(b)}$.", f"$(-{m})^2 = {m * m}$."], f"$(-{m})^2{sgn(b)} = {m * m}{sgn(b)} = {m * m + b}$.")
    if level == 3:
        out = a * k + b
        return p.num(s, 3, f"$f(x) = {rule}$ and $f(x) = {out}$. What was the input?", k, f"solve(Eq({a}*x{sgn(b)}, {out}), x)",
                     [(a * out + b, f"That's $f({out})$. Here ${out}$ is the output.")],
                     [f"The output is ${out}$: ${rule} = {out}$.", "Solve for $x$."], f"${rule} = {out}$, so ${a}x = {out - b}$ and $x = {k}$.", equation=f"Eq({a}*x{sgn(b)}, {out})")
    c = nz(r, -6, 6)
    return p.num(s, 4, f"$f(x) = {a}x$ and $g(x) = x{sgn(c)}$. Find $f(g({k}))$.", a * (k + c), f"{a}*({k}{sgn(c)})",
                 [(a * k + c, "That's $g(f(x))$. The inside one goes first."), (k + c, "That's only the inside. Now put it into $f$.")],
                 [f"Inside first: $g({k}) = {k}{sgn(c)}$.", f"Then multiply by ${a}$."], f"$g({k}) = {k + c}$, and $f({k + c}) = {a * (k + c)}$.")


def fn_domain(p, r, level):
    s = "domain-range"
    k = nz(r, -9, 9)
    if level == 1:
        t = r.randint(2, 20)
        return p.num(s, 1, f"Which number is **not** in the domain of $f(x) = \\frac{{{t}}}{{x{sgn(-k)}}}$?", k, f"solve(Eq(x{sgn(-k)}, 0), x)",
                     [(-k, "Put it in: the bottom isn't $0$ there."), (0, f"At $0$ the bottom is ${-k}$, which is fine.")],
                     ["Dividing by $0$ breaks it.", f"When is $x{sgn(-k)} = 0$?"], f"At $x = {k}$ the bottom is $0$.", equation=f"Eq(x{sgn(-k)}, 0)")
    if level == 2:
        return p.num(s, 2, f"What is the **smallest** number you can put into $f(x) = \\sqrt{{x{sgn(-k)}}}$?", k, f"solve(Eq(x{sgn(-k)}, 0), x)",
                     [(-k, "Put it in and check what's under the root."), (0, "Check what's under the root at $0$. Is it the smallest that works?")],
                     ["What's under the root can't be negative.", f"$x{sgn(-k)} \\ge 0$."], f"$x{sgn(-k)} \\ge 0$ means $x \\ge {k}$, so the smallest is ${k}$.", equation=f"Eq(x{sgn(-k)}, 0)")
    if level == 3:
        h, k = nz(r, -4, 4), nz(r, -5, 5)
        return p.num(s, 3, f"What is the **smallest** output of $y = {vf(h, k)}$?", k, f"({h} - ({h}))**2{sgn(k)}",
                     [(h, "That's the input where it happens. How high is it there?"), (h * h + k, "That's the output at $x = 0$. It can go lower.")],
                     ["A square is never below $0$.", f"The square is $0$ at $x = {h}$."], f"The squared part is at least $0$, so $y$ is at least ${k}$.",
                     plot={"f": svf(h, k), "tex": f"y = {vf(h, k)}", "ask": "vertexY"})
    a, m = r.randint(2, 6), r.randint(2, 9)
    return p.num(s, 4, f"What is the **smallest** number you can put into $f(x) = \\sqrt{{{a}x - {a * m}}}$?", m, f"solve(Eq({a}*x - {a * m}, 0), x)",
                 [(a * m, f"Divide by ${a}$ too."), (-m, "Put it in: what's under the root?")],
                 ["What's under the root can't be negative.", f"${a}x \\ge {a * m}$."], f"${a}x - {a * m} \\ge 0$ means $x \\ge {m}$.", equation=f"Eq({a}*x - {a * m}, 0)")


def fn_shifts(p, r, level):
    s = "function-shifts"
    h, k = nz(r, -4, 4), nz(r, -4, 4)
    side, vert = f"{'right' if h > 0 else 'left'} ${abs(h)}$", f"{'up' if k > 0 else 'down'} ${abs(k)}$"

    def ask(level_, h_, k_, how, wrong, hints):
        return p.expr(s, level_, f"The graph of $y = x^2$ moves {how}. What is its new equation? $y = $ ?", svf(h_, k_), f"(x - ({h_}))**2 + ({k_})", wrong, hints,
                      f"{hints[-1]} So $y = {vf(h_, k_)}$.", plot={"f": svf(h_, k_), "tex": f"y = {vf(h_, k_)}", "base": "x**2", "baseTex": "y = x^2", "by": [h_, k_], "ask": "moved"})

    if level == 1:
        return ask(1, 0, k, vert, [(svf(0, -k), "That goes the other way."), (svf(-k, 0), "Inside the bracket moves it sideways.")],
                   ["Up and down happen outside the square.", f"{'Add' if k > 0 else 'Subtract'} ${abs(k)}$ at the end."])
    if level == 2:
        return ask(2, h, 0, side, [(svf(-h, 0), "Inside changes go the opposite way to what you'd expect."), (svf(0, h), "Outside the bracket moves it up or down.")],
                   ["Sideways happens inside the square.", f"The bracket has to be $0$ at $x = {h}$."])
    if level == 3:
        return ask(3, h, k, f"{side} and {vert}", [(svf(-h, k), "Check the sideways move: inside goes the opposite way."), (svf(k, h), "Those two are swapped.")],
                   ["Sideways goes inside, up and down goes outside.", f"The lowest point moves to $({h}, {k})$."])
    a, b = r.randint(-6, 6), r.randint(-6, 6)
    across = r.choice([True, False])
    ans, src = (a + h, f"{a} + ({h})" if h < 0 else f"{a} + {h}") if across else (b + k, f"{b} + ({k})" if k < 0 else f"{b} + {k}")
    return p.num(s, 4, f"The point $({a}, {b})$ is on the graph of $f$. Where is it on $y = f(x{sgn(-h)}){sgn(k)}$? Enter its new ${'x' if across else 'y'}$-value.", ans, src,
                 [(a - h if across else b - k, "That moves it the wrong way."), (b + k if across else a + h, f"That's the new ${'y' if across else 'x'}$-value.")],
                 [f"Inside: {side}. Outside: {vert}.", f"Start from ${a if across else b}$."], f"It moves {side} and {vert}, to $({a + h}, {b + k})$.")


def fn_inverse(p, r, level):
    s = "inverse-functions"
    a, b = r.randint(2, 9), nz(r, -9, 9)
    undo = f"{'Subtract' if b > 0 else 'Add'} ${abs(b)}$"
    if level == 1:
        return p.expr(s, 1, f"$f(x) = x{sgn(b)}$. Find $f^{{-1}}(x)$.", f"x{sgn(-b)}", f"solve(Eq(x, y{sgn(b)}), y)",
                      [(f"x{sgn(b)}", "That's $f$ itself. What undoes it?"), (f"-x{sgn(-b)}", "The $x$ stays positive.")],
                      [f"$f$ {'adds' if b > 0 else 'subtracts'} ${abs(b)}$.", "Do the opposite."], f"{undo} to undo it: $x{sgn(-b)}$.")
    if level == 2:
        return p.expr(s, 2, f"$f(x) = {poly((a, 'x'), (b, ''))}$. Find $f^{{-1}}(x)$.", f"(x{sgn(-b)})/{a}", f"solve(Eq(x, {a}*y{sgn(b)}), y)",
                      [(f"x/{a}{sgn(-b)}", f"Undo the ${b}$ first, then divide **all** of it by ${a}$."), (f"(x{sgn(b)})/{a}", "Do the opposite of each step.")],
                      [f"Swap: $x = {poly((a, 'y'), (b, ''))}$.", f"{undo}, then divide by ${a}$."], f"{undo}, then divide by ${a}$: $\\frac{{x{sgn(-b)}}}{{{a}}}$.")
    if level == 3:
        return p.expr(s, 3, f"$f(x) = \\frac{{x}}{{{a}}}{sgn(b)}$. Find $f^{{-1}}(x)$.", f"{a}*(x{sgn(-b)})", f"solve(Eq(x, y/{a}{sgn(b)}), y)",
                      [(f"{a}*x{sgn(-b)}", f"Undo the ${b}$ first, then multiply **all** of it by ${a}$."), (f"(x{sgn(-b)})/{a}", f"Undo dividing by ${a}$ by multiplying.")],
                      [f"Swap: $x = \\frac{{y}}{{{a}}}{sgn(b)}$.", f"{undo}, then multiply by ${a}$."], f"{undo}, then multiply by ${a}$: ${a}(x{sgn(-b)})$.")
    return p.expr(s, 4, f"$f(x) = {a}(x{sgn(b)})$. Find $f^{{-1}}(x)$.", f"x/{a}{sgn(-b)}", f"solve(Eq(x, {a}*(y{sgn(b)})), y)",
                  [(f"(x{sgn(-b)})/{a}", f"The last thing $f$ did was multiply by ${a}$, so undo that first."), (f"{a}*x{sgn(-b)}", f"Undo multiplying by ${a}$ by dividing.")],
                  [f"Swap: $x = {a}(y{sgn(b)})$.", f"Divide by ${a}$ first."], f"Divide by ${a}$, then {undo[0].lower()}{undo[1:]}: $\\frac{{x}}{{{a}}}{sgn(-b)}$.")


# ======================= Quadratics =======================

def q_parabola(p, r, level):
    s = "parabolas"
    h, k = nz(r, -4, 4), nz(r, -6, 6)
    a = 1 if level < 4 else r.choice([-2, -1, 2])
    b, c = -2 * a * h, a * h * h + k
    eq, seq = quad(a, b, c), squad(a, b, c)
    plot = {"f": seq, "tex": f"y = {eq}"}
    if level == 1:
        return p.num(s, 1, f"What is the $x$-value of the vertex of $y = {eq}$?", h, f"-({b})/(2*{a})",
                     [(-h, f"$b$ is ${b}$, so $-b$ is ${-b}$."), (-b, "Divide by $2a$ too.")],
                     ["Use $x = \\frac{-b}{2a}$.", f"$a = {a}$ and $b = {b}$."], f"$\\frac{{{-b}}}{{2}} = {h}$.", plot={**plot, "ask": "vertexX"})
    if level == 2:
        m, n = r.randint(-7, 7), r.randint(-7, 7)
        if m >= n or m + n == 0:
            return False
        return p.num(s, 2, f"A parabola crosses the $x$-axis at ${m}$ and ${n}$. What is the $x$-value of its vertex?", F(m + n, 2), f"({m} + ({n}))/2" if n < 0 else f"({m} + {n})/2",
                     [(m + n, "Halfway is the sum divided by $2$."), (n - m, "That's how far apart they are.")],
                     ["The two sides mirror each other.", f"What's halfway between ${m}$ and ${n}$?"], f"Halfway: add them to get ${m + n}$, then divide by $2$.")
    return p.num(s, level, f"What is the $y$-value of the vertex of $y = {eq}$?", k, f"({a})*({h})**2 + ({b})*({h}) + ({c})",
                 [(h, "That's the $x$-value. Put it back in."), (c, "That's where it crosses the $y$-axis.")],
                 [f"First $x = \\frac{{-b}}{{2a}} = {h}$.", f"Put $x = {h}$ into the equation."], f"The vertex is at $x = {h}$, and the height there is ${k}$.", plot={**plot, "ask": "vertexY"})


def q_vertex(p, r, level):
    s = "vertex-form"
    h, k = nz(r, -4, 4), nz(r, -5, 5)
    if level == 1:
        return p.num(s, 1, f"What is the $x$-value of the vertex of $y = {vf(h, k)}$?", h, f"solve(Eq(x{sgn(-h)}, 0), x)",
                     [(-h, f"When is $x{sgn(-h)}$ equal to $0$?"), (k, "That's the height. $x$ comes from inside the bracket.")],
                     ["Look inside the bracket.", f"Solve $x{sgn(-h)} = 0$."], f"The bracket is $0$ at $x = {h}$. The vertex is $({h}, {k})$.",
                     plot={"f": svf(h, k), "tex": f"y = {vf(h, k)}", "ask": "vertexX"})
    if level == 2:
        return p.expr(s, 2, f"A parabola has the same shape as $y = x^2$, with its vertex at $({h}, {k})$. Write it in vertex form. $y = $ ?", svf(h, k), f"(x - ({h}))**2 + ({k})",
                      [(svf(-h, k), "Check the sign inside: the bracket is $0$ at the vertex."), (svf(k, h), "Those two are swapped.")],
                      ["$y = (x - h)^2 + k$.", f"$h = {h}$ and $k = {k}$."], f"$y = {vf(h, k)}$.", form="vertex",
                      plot={"f": svf(h, k), "tex": f"y = {vf(h, k)}", "base": "x**2", "baseTex": "y = x^2", "by": [h, k], "ask": "moved"})
    a = 1 if level == 3 else r.choice([2, 3])
    A = "" if a == 1 else str(a)
    if level == 3 or r.random() < 0.5:
        e = quad(a, -2 * a * h, a * h * h + k)
        return p.expr(s, level, f"Expand $y = {A}{vf(h, k)}$. $y = $ ?", squad(a, -2 * a * h, a * h * h + k), f"{a}*{svf(h, k)}",
                      [(squad(a, 0, a * h * h + k), "Squaring a bracket gives a middle term too."), (squad(a, -2 * a * h, a * h * h), f"Don't forget the ${k}$ at the end.")],
                      [f"${bi(1, -h)}^2 = {quad(1, -2 * h, h * h)}$.", f"Then {f'multiply it all by ${a}$ and ' if a > 1 else ''}combine the ${k}$."], f"${e}$.", form="expanded")
    a, d = r.choice([-3, -2, 2, 3, 4]), r.choice([1, 2, 3])
    return p.num(s, 4, f"A parabola has vertex $({h}, {k})$ and goes through $({h + d}, {a * d * d + k})$. What is $a$ in $y = a{vf(h, k)}$?", a,
                 f"solve(Eq(a*({h + d} - ({h}))**2{sgn(k)}, {a * d * d + k}), a)",
                 [(a * d, "Square the bracket before dividing."), (a * d * d, "Divide by the squared bracket too.")],
                 [f"Put in $x = {h + d}$ and $y = {a * d * d + k}$.", f"${a * d * d + k} = {'' if d == 1 else d * d}a{sgn(k)}$."],
                 f"${a * d * d + k} = {'' if d == 1 else d * d}a{sgn(k)}$, so $a = {a}$.")


def _which(r):
    return r.choice([(0, "smaller"), (1, "larger")])


def q_roots(p, r, level):
    s = "solve-by-square-roots"
    i, word = _which(r)
    n = r.randint(2, 12)
    pm = lambda h, m: (h - m, h + m)[i]  # noqa: E731
    if level == 1:
        return p.num(s, 1, f"Solve $x^2 = {n * n}$. What is the {'negative' if i == 0 else 'positive'} solution?", pm(0, n), root(f"x**2, {n * n}", i),
                     [(-pm(0, n), "That's the other one."), (F(n * n, 2), "Square root, not half.")],
                     [f"What squared is ${n * n}$?", "Remember both signs."], f"$x = \\pm {n}$.")
    if level == 2:
        a, b, n = r.randint(2, 5), nz(r, -9, 9), r.randint(2, 7)
        c = a * n * n + b
        return p.num(s, 2, f"Solve ${a}x^2{sgn(b)} = {c}$. What is the {'negative' if i == 0 else 'positive'} solution?", pm(0, n), root(f"{a}*x**2{sgn(b)}, {c}", i),
                     [(-pm(0, n), "That's the other one."), (n * n, "That's $x^2$. Take the square root.")],
                     [f"Get $x^2$ alone: ${a}x^2 = {a * n * n}$.", f"$x^2 = {n * n}$."], f"$x^2 = {n * n}$, so $x = \\pm {n}$.")
    h = nz(r, -7, 7)
    if level == 3:
        return p.num(s, 3, f"Solve ${bi(1, -h)}^2 = {n * n}$. What is the **{word}** solution?", pm(h, n), root(f"(x{sgn(-h)})**2, {n * n}", i),
                     [(pm(h, n) + (2 * n if i == 0 else -2 * n), "That's the other one."), (pm(0, n), f"That's $x{sgn(-h)}$. One more step.")],
                     [f"$x{sgn(-h)} = \\pm {n}$.", f"Use ${'-' if i == 0 else '+'}{n}$ for the {word} one."], f"$x = {h} + {n} = {h + n}$ or $x = {h} - {n} = {h - n}$.")
    n = r.randint(2, 19)
    if not surd(n):
        return False
    sg = "-" if i == 0 else "+"
    return p.expr(s, 4, f"Solve ${bi(1, -h)}^2 = {n}$. Enter the **{word}** solution, exactly.", f"{h} {sg} sqrt({n})", root(f"(x{sgn(-h)})**2, {n}", i),
                  [(f"{h} {'+' if i == 0 else '-'} sqrt({n})", "That's the other one."), (f"{-h} {sg} sqrt({n})", f"Undo the ${-h}$ on both sides.")],
                  [f"$x{sgn(-h)} = \\pm\\sqrt{{{n}}}$.", "The √ key is on the f(x) page."], f"$x = {h} {sg} \\sqrt{{{n}}}$.")


def q_complete(p, r, level):
    s = "completing-the-square"
    m = nz(r, -9, 9)  # half the middle number
    if abs(m) < 2:
        return False
    if level == 1:
        return p.num(s, 1, f"What number completes the square? $x^2{sgn(2 * m)}x + {{?}}$", m * m, f"({2 * m}/2)**2",
                     [(4 * m * m, "Halve it before you square."), (abs(m), "That's half. Now square it."), (-m * m, "A negative squared is positive.")],
                     [f"Half of ${2 * m}$ is ${m}$.", "Square it."], f"Half of ${2 * m}$ is ${m}$, and its square is ${m * m}$.")
    if level == 2:
        k = nz(r, -12, 12)
        c = m * m + k
        if c == 0:
            return False
        return p.expr(s, 2, f"Write ${quad(1, 2 * m, c)}$ in the form $(x + h)^2 + k$.", svf(-m, k), squad(1, 2 * m, c),
                      [(svf(-m, c), f"You added ${m * m}$, so take ${m * m}$ away as well."), (svf(m, k), "Check the sign in the bracket.")],
                      [f"Half of ${2 * m}$ is ${m}$, squared is ${m * m}$.", f"${c} - {m * m} = {k}$."], f"$({quad(1, 2 * m, m * m)}) - {m * m}{sgn(c)} = {vf(-m, k)}$.", form="vertex")
    i, word = _which(r)
    if level == 3:
        n = r.randint(1, 9)
        c = n * n - m * m
        if c == 0:
            return False
        want = -m + (n if i else -n)
        return p.num(s, 3, f"Solve $x^2{sgn(2 * m)}x = {c}$ by completing the square. What is the **{word}** solution?", want, root(f"x**2{sgn(2 * m)}*x, {c}", i),
                     [(-m - (n if i else -n), "That's the other one."), (n if i else -n, f"That's $x{sgn(m)}$. One more step.")],
                     [f"Add ${m * m}$ to both sides: ${vf(-m, 0)} = {n * n}$.", f"$x{sgn(m)} = \\pm {n}$."], f"${vf(-m, 0)} = {n * n}$, so $x = {-m} \\pm {n}$.")
    n = r.randint(2, 19)
    if not surd(n) or abs(m) > 6 or m * m == n:
        return False
    sg = "+" if i else "-"
    e = quad(1, 2 * m, m * m - n)
    return p.expr(s, 4, f"Solve ${e} = 0$. Enter the **{word}** solution, exactly.", f"{-m} {sg} sqrt({n})", root(f"{squad(1, 2 * m, m * m - n)}, 0", i),
                  [(f"{-m} {'-' if i else '+'} sqrt({n})", "That's the other one."), (f"{m} {sg} sqrt({n})", f"$x{sgn(m)}$ equals the root, so move the ${m}$ across.")],
                  [f"Complete the square: ${vf(-m, 0)} = {n}$.", f"$x{sgn(m)} = \\pm\\sqrt{{{n}}}$."], f"${vf(-m, 0)} = {n}$, so $x = {-m} \\pm \\sqrt{{{n}}}$.")


def q_formula(p, r, level):
    s = "quadratic-formula"
    if level == 1:
        a, b, c = r.randint(1, 4), nz(r, -9, 9), nz(r, -6, 6)
        return p.num(s, 1, f"For ${quad(a, b, c)} = 0$, what is $b^2 - 4ac$?", b * b - 4 * a * c, f"({b})**2 - 4*{a}*({c})",
                     [(b * b + 4 * a * c, "Check the sign of $4ac$."), (2 * b - 4 * a * c, "Square $b$, don't double it.")],
                     [f"$a = {a}$, $b = {b}$, $c = {c}$.", f"$b^2 = {b * b}$ and $4ac = {4 * a * c}$."], f"${b * b}{sgn(-4 * a * c)} = {b * b - 4 * a * c}$.")
    if level == 2:
        h, k = nz(r, -3, 3), r.choice([-4, -3, -2, -1, 0, 0, 1, 2, 3])
        b, c = -2 * h, h * h + k
        if c == 0:
            return False
        n, d = (2, 1, 0)[(k >= 0) + (k > 0)], b * b - 4 * c
        why = {2: "positive, so there are two", 1: "zero, so there's one", 0: "negative, so there are none"}[n]
        return p.num(s, 2, f"How many real solutions does ${quad(1, b, c)} = 0$ have?", n, str(n),
                     [(v, "Check whether $b^2 - 4ac$ is positive, zero or negative.") for v in (0, 1, 2) if v != n],
                     ["Work out $b^2 - 4ac$.", "Positive: two. Zero: one. Negative: none."], f"$b^2 - 4ac = {b * b}{sgn(-4 * c)} = {d}$. That's {why}.",
                     plot={"f": squad(1, b, c), "tex": f"y = {quad(1, b, c)}", "ask": "count"})
    i, word = _which(r)
    if level == 3:
        a, m, n = r.choice([2, 3]), nz(r, -7, 7), nz(r, -5, 5)  # (ax + m)(x + n)
        b, c = a * n + m, m * n
        if m % a == 0 or b == 0:
            return False
        lo, hi = sorted([F(-m, a), F(-n)])
        D = b * b - 4 * a * c
        return p.num(s, 3, f"Solve ${quad(a, b, c)} = 0$. What is the **{word}** solution?", hi if i else lo, root(f"{squad(a, b, c)}, 0", i),
                     [(lo if i else hi, "That's the other one."), (-(lo if i else hi), "Check the sign of $-b$.")],
                     [f"$b^2 - 4ac = {D}$, and $\\sqrt{{{D}}} = {isqrt(D)}$.", f"$\\frac{{{-b} \\pm {isqrt(D)}}}{{{2 * a}}}$."],
                     f"$x = \\frac{{{-b} \\pm {isqrt(D)}}}{{{2 * a}}}$. Use the ${'+' if i else '-'}$ for the {word} one.")
    b, c = r.choice([-7, -5, -3, -1, 1, 3, 5, 7]), nz(r, -6, 6)
    d = b * b - 4 * c
    if d <= 0 or not surd(d):
        return False
    sg = "+" if i else "-"
    return p.expr(s, 4, f"Solve ${quad(1, b, c)} = 0$. Enter the **{word}** solution, exactly.", f"({-b} {sg} sqrt({d}))/2", root(f"{squad(1, b, c)}, 0", i),
                  [(f"({-b} {'-' if i else '+'} sqrt({d}))/2", "That's the other one."), (f"({b} {sg} sqrt({d}))/2", f"$-b$ is ${-b}$."), (f"{-b} {sg} sqrt({d})/2", "The whole top is divided by $2$.")],
                  [f"$b^2 - 4ac = {b * b}{sgn(-4 * c)} = {d}$.", f"$\\frac{{{-b} \\pm \\sqrt{{{d}}}}}{{2}}$."], f"$x = \\frac{{{-b} {sg} \\sqrt{{{d}}}}}{{2}}$.")


GENERATORS_FQ = [fn_notation, fn_domain, fn_shifts, fn_inverse, q_parabola, q_vertex, q_roots, q_complete, q_formula]
