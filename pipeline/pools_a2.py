"""Review-problem templates for Algebra 2, units 1-3 (exponents, polynomials, factoring).
Imported by pools_src.py. Keys are built from the problem's own numbers and re-checked by
SymPy in verify.py against an expression that isn't the key (the unfactored or unexpanded form).
"""
from __future__ import annotations

import random

from pools_more import nz, poly


def pw(b: str, k: int) -> str:
    return b if k == 1 else f"{b}^{{{k}}}"


def quad(a: int, b: int, c: int) -> str:
    return poly((a, "x^2"), (b, "x"), (c, ""))


def squad(a: int, b: int, c: int) -> str:
    return f"{a}*x**2 + ({b})*x + ({c})"


def bi(a: int, c: int) -> str:
    """LaTeX (ax + c)."""
    return f"({poly((a, 'x'), (c, ''))})"


def sbi(a: int, c: int) -> str:
    return f"({a}*x {'+' if c >= 0 else '-'} {abs(c)})" if a != 1 else f"(x {'+' if c >= 0 else '-'} {abs(c)})"


# ======================= Exponents =======================

def powers_mul_div(p, r, level):
    s = "multiply-divide-powers"
    m, n = r.randint(2, 9), r.randint(2, 9)
    if level == 1:
        return p.expr(s, 1, f"Simplify $x^{{{m}}} \\cdot x^{{{n}}}$.", f"x**{m + n}", f"x**{m}*x**{n}",
                      [(f"x**{m * n}", "Same base multiplied: add the exponents."), (f"2*x**{m + n}", "No $2$ appears: it's all one product of $x$'s.")],
                      [f"${m}$ copies and ${n}$ more copies.", f"${m} + {n}$."], f"${m} + {n} = {m + n}$, so $x^{{{m + n}}}$.", form="simplified")
    if level == 2:
        if m <= n:
            return False
        return p.expr(s, 2, f"Simplify $\\frac{{x^{{{m}}}}}{{x^{{{n}}}}}$.", f"x**{m - n}", f"x**{m}/x**{n}",
                      [(f"x**{m + n}", "Dividing takes copies away: subtract.")],
                      [f"${n}$ of the ${m}$ copies cancel.", f"${m} - {n}$."], f"${m} - {n} = {m - n}$, so ${pw('x', m - n)}$.", form="simplified")
    a, b = r.randint(2, 9), r.randint(2, 6)
    if level == 3:
        return p.expr(s, 3, f"Simplify ${a}x^{{{m}}} \\cdot {b}x^{{{n}}}$.", f"{a * b}*x**{m + n}", f"{a}*x**{m}*{b}*x**{n}",
                      [(f"{a + b}*x**{m + n}", "The numbers in front multiply."), (f"{a * b}*x**{m * n}", "The exponents add.")],
                      [f"Numbers: ${a} \\cdot {b}$.", f"Exponents: ${m} + {n}$."], f"${a} \\cdot {b} = {a * b}$ and $x^{{{m + n}}}$.", form="simplified")
    if m <= n:
        return False
    return p.expr(s, 4, f"Simplify $\\frac{{{a * b}x^{{{m}}}}}{{{b}x^{{{n}}}}}$.", f"{a}*x**{m - n}", f"{a * b}*x**{m}/({b}*x**{n})",
                  [(f"{a * b - b}*x**{m - n}", "The numbers divide, they don't subtract."), (f"{a}*x**{m + n}", "Dividing subtracts exponents.")],
                  [f"${a * b} \\div {b}$.", f"${m} - {n}$ copies are left."], f"${a * b} \\div {b} = {a}$ and $x^{{{m} - {n}}} = {pw('x', m - n)}$.", form="simplified")


def powers_pow(p, r, level):
    s = "powers-of-powers"
    m, n = r.randint(2, 7), r.randint(2, 5)
    if level == 1:
        return p.expr(s, 1, f"Simplify $(x^{{{m}}})^{{{n}}}$.", f"x**{m * n}", f"(x**{m})**{n}",
                      [(f"x**{m + n}", "A power of a power multiplies the exponents."), (f"x**{m ** n}", f"Multiply: ${m} \\cdot {n}$.")],
                      [f"${n}$ groups of ${m}$ copies.", f"${m} \\cdot {n}$."], f"${m} \\cdot {n} = {m * n}$.", form="simplified")
    a = r.randint(2, 9)
    if level == 2:
        return p.expr(s, 2, f"Simplify $({a}x)^2$.", f"{a * a}*x**2", f"({a}*x)**2",
                      [(f"{a}*x**2", f"The ${a}$ gets squared too."), (f"{2 * a}*x**2", f"${a}^2$ is ${a} \\cdot {a}$.")],
                      [f"$({a}x)({a}x)$.", f"${a} \\cdot {a} = {a * a}$."], f"${a * a}x^2$.", form="simplified")
    if level == 3:
        a, k = r.choice([(2, 3), (3, 2), (4, 2), (5, 2), (2, 4), (3, 3), (6, 2), (2, 5)])
        return p.expr(s, 3, f"Simplify $({a}x^{{{m}}})^{{{k}}}$.", f"{a ** k}*x**{m * k}", f"({a}*x**{m})**{k}",
                      [(f"{a}*x**{m * k}", f"The ${a}$ is inside, so it gets the power too."), (f"{a * k}*x**{m * k}", f"${a}^{k}$ isn't ${a} \\cdot {k}$."), (f"{a ** k}*x**{m + k}", "Multiply the exponents.")],
                      [f"${a}^{k} = {a ** k}$.", f"$(x^{{{m}}})^{k} = x^{{{m} \\cdot {k}}}$."], f"${a}^{k} = {a ** k}$ and $x^{{{m * k}}}$.", form="simplified")
    a = r.randint(2, 4)
    q = r.randint(2, 6)
    return p.expr(s, 4, f"Simplify $({a}x^{{{m}}})^2 \\cdot x^{{{q}}}$.", f"{a * a}*x**{2 * m + q}", f"({a}*x**{m})**2*x**{q}",
                  [(f"{a * a}*x**{2 * m * q}", "After the brackets are gone, multiplying adds exponents."), (f"{a}*x**{2 * m + q}", f"Square the ${a}$ too.")],
                  [f"Brackets first: ${a * a}x^{{{2 * m}}}$.", f"Then add: ${2 * m} + {q}$."], f"${a * a}x^{{{2 * m}}} \\cdot x^{{{q}}} = {a * a}x^{{{2 * m + q}}}$.", form="simplified")


def powers_neg(p, r, level):
    s = "negative-exponents"
    b, n = r.randint(2, 10), r.randint(1, 3)
    if level == 1:
        b, n = r.choice([(b, 1), (b, 2), (2, 3), (3, 3), (2, 4), (10, 3)])
        flip = f"$\\frac{{1}}{{{b ** n}}}$"
        return p.num(s, 1, f"What is ${b}^{{-{n}}}$? Enter a fraction.", f"1/{b ** n}", f"{b}**(-{n})",
                     [(-(b ** n), "The minus in the exponent means divide, not negative."), (b ** n, "Flip it: it goes on the bottom.")],
                     [f"$\\frac{{1}}{{{pw(str(b), n)}}}$.", f"${pw(str(b), n)} = {b ** n}$."], f"${b}^{{-{n}}} = $ {flip}.")
    k = r.randint(2, 9)
    if level == 2:
        return p.num(s, 2, f"What is ${b}^0 + {k}$?", 1 + k, f"{b}**0 + {k}",
                     [(k, "Anything but $0$ to the power $0$ is $1$, not $0$."), (b + k, f"${b}^0$ is $1$, not ${b}$.")],
                     [f"${b}^0 = 1$.", f"$1 + {k}$."], f"$1 + {k} = {1 + k}$.")
    if level == 3:
        return p.expr(s, 3, f"Write ${k}x^{{-{n + 1}}}$ with a positive exponent.", f"{k}/x**{n + 1}", f"{k}*x**(-{n + 1})",
                      [(f"1/({k}*x**{n + 1})", f"Only the $x$ has the exponent. The ${k}$ stays on top."), (f"-{k}*x**{n + 1}", "A negative exponent means divide.")],
                      ["The exponent belongs to the $x$ only.", f"$x^{{-{n + 1}}} = \\frac{{1}}{{x^{n + 1}}}$."], f"$\\frac{{{k}}}{{x^{n + 1}}}$.", form="positive")
    m = r.randint(2, 6)
    q = m + r.randint(2, 6)
    d = q - m
    return p.expr(s, 4, f"Simplify $\\frac{{x^{{{m}}}}}{{x^{{{q}}}}}$. Use a positive exponent.", f"1/x**{d}", f"x**{m}/x**{q}",
                  [(f"x**{d}", "There are more $x$'s on the bottom, so that's where the leftovers are."), (f"1/x**{q + m}", "Subtract the exponents.")],
                  [f"${m}$ pairs cancel.", f"${q} - {m} = {d}$ are left on the bottom."], f"$x^{{{m} - {q}}} = x^{{-{d}}} = \\frac{{1}}{{x^{{{d}}}}}$.", form="positive")


# ======================= Polynomials =======================

def poly_add(p, r, level):
    s = "add-subtract-polynomials"
    hi = 6 if level < 3 else 9
    a, b, c = r.randint(2, 7), nz(r, -hi, hi), nz(r, -hi, hi)
    d, e, f = r.randint(1, 7), nz(r, -hi, hi), nz(r, -hi, hi)
    if level == 1:
        b, e, c, f = abs(b), abs(e), 0, 0
    sign = 1 if level in (1, 2) else -1
    if level == 4:
        a, d = d, a + d  # leading term goes negative
    A, B, C = a + sign * d, b + sign * e, c + sign * f
    if B == 0 or A == 0 or (level > 1 and C == 0):
        return False
    op = "+" if sign == 1 else "-"
    wrong = [(squad(a - d, b + e, c + f), "The minus hits every term in the second bracket.")] if sign < 0 else [(squad(A, b - e, C), "Check the $x$ terms.")]
    if level == 1:
        wrong.append((f"{A}*x**4 + {B}*x**2", "Adding doesn't change the exponents."))
    flipped = f" After flipping signs: ${quad(a, b, c)} {'-' if d > 0 else '+'} {poly((abs(d), 'x^2'), (-e, 'x'), (-f, ''))}$." if sign < 0 else ""
    return p.expr(s, level, f"{'Add' if sign == 1 else 'Subtract'}: $({quad(a, b, c)}) {op} ({quad(d, e, f)})$.", squad(A, B, C),
                  f"({squad(a, b, c)}) {op} ({squad(d, e, f)})", wrong,
                  ["Flip every sign in the second bracket first." if sign < 0 else "Combine terms with the same power.", "Go power by power: $x^2$, then $x$, then numbers."],
                  f"{flipped} That gives ${quad(A, B, C)}$.".strip(), form="expanded")


def poly_mul(p, r, level):
    s = "multiply-polynomials"
    if level == 1:
        a, b = r.randint(2, 7), nz(r, -9, 9)
        return p.expr(s, 1, f"Expand ${a}x{bi(1, b)}$.", f"{a}*x**2 + ({a * b})*x", f"{a}*x*(x + ({b}))",
                      [(f"{a}*x**2 + ({b})", f"The ${a}x$ multiplies the ${b}$ too."), (f"{a}*x**2 + ({b})*x", f"${a} \\cdot {b if b > 0 else f'({b})'}$.")],
                      [f"${a}x \\cdot x = {a}x^2$.", f"${a}x \\cdot {b if b > 0 else f'({b})'}$."], f"${poly((a, 'x^2'), (a * b, 'x'))}$.", form="expanded")
    m, n = nz(r, -9, 9), nz(r, -9, 9)
    if level == 2:
        m, n = abs(m), abs(n)
    a = r.randint(2, 4) if level == 4 else 1
    if m + n == 0 or a * n + m == 0 or m == n or (level == 3 and m > 0 and n > 0):
        return False
    mid = a * n + m
    return p.expr(s, level, f"Expand ${bi(a, m)}{bi(1, n)}$.", squad(a, mid, m * n), f"({a}*x + ({m}))*(x + ({n}))",
                  [(f"{a}*x**2 + ({m * n})", "That's only two of the four boxes. The middle ones count too."), (squad(a, mid, -m * n), "Check the sign of the last box."), (squad(a, m * n, mid), "The last box is the product; the middle is the sum.")],
                  [f"Middle boxes: ${poly((a * n, 'x'))}$ and ${poly((m, 'x'))}$.", f"Last box: ${m} \\cdot {n if n > 0 else f'({n})'} = {m * n}$."],
                  f"${poly((a, 'x^2'), (a * n, 'x'), (m, 'x'), (m * n, ''))} = {quad(a, mid, m * n)}$.", form="expanded")


def poly_special(p, r, level):
    s = "special-products"
    b = r.randint(2, 12)
    if level == 1:
        return p.expr(s, 1, f"Expand $(x + {b})^2$.", squad(1, 2 * b, b * b), f"(x + {b})**2",
                      [(f"x**2 + {b * b}", "Don't lose the two middle boxes."), (squad(1, b, b * b), "The middle is doubled.")],
                      [f"Two middle boxes of ${b}x$.", f"${b}^2 = {b * b}$."], f"$x^2 + 2 \\cdot {b}x + {b * b} = {quad(1, 2 * b, b * b)}$.", form="expanded")
    if level == 2:
        return p.expr(s, 2, f"Expand $(x + {b})(x - {b})$.", f"x**2 - {b * b}", f"(x + {b})*(x - {b})",
                      [(f"x**2 + {b * b}", "Plus times minus is minus."), (squad(1, -2 * b, -b * b), "The middle boxes cancel.")],
                      ["The two middle boxes are opposites.", f"${b}^2 = {b * b}$."], f"$x^2 - {b * b}$.", form="expanded")
    if level == 3:
        return p.expr(s, 3, f"Expand $(x - {b})^2$.", squad(1, -2 * b, b * b), f"(x - {b})**2",
                      [(squad(1, -2 * b, -b * b), "A negative squared is positive."), (f"x**2 - {b * b}", "Don't lose the middle boxes."), (squad(1, 2 * b, b * b), "The middle keeps the minus.")],
                      [f"Two middle boxes of $-{b}x$.", f"$(-{b})^2 = {b * b}$."], f"${quad(1, -2 * b, b * b)}$.", form="expanded")
    a, b = r.randint(2, 5), nz(r, -7, 7)
    return p.expr(s, 4, f"Expand $({poly((a, 'x'), (b, ''))})^2$.", squad(a * a, 2 * a * b, b * b), f"({a}*x + ({b}))**2",
                  [(squad(a, 2 * a * b, b * b), f"$({a}x)^2 = {a * a}x^2$."), (squad(a * a, a * b, b * b), "The middle is doubled."), (f"{a * a}*x**2 + {b * b}", "Don't lose the middle boxes.")],
                  [f"$({a}x)^2 = {a * a}x^2$.", f"Middle: $2 \\cdot {a}x \\cdot {b if b > 0 else f'({b})'}$."], f"${quad(a * a, 2 * a * b, b * b)}$.", form="expanded")


# ======================= Factoring =======================

def fac_gcf(p, r, level):
    from math import gcd

    s = "factor-gcf"
    g = r.randint(2, 9)
    a, b = r.randint(1 if level < 3 else 2, 7), nz(r, -9, 9)
    if gcd(a, abs(b)) != 1:
        return False
    if level == 1:
        b = abs(b)
    if level in (1, 2):
        return p.expr(s, level, f"Factor ${poly((g * a, 'x'), (g * b, ''))}$ completely.", f"{g}*{sbi(a, b)}", f"{g * a}*x + ({g * b})",
                      [(f"{g}*({a}*x + ({g * b}))", f"Divide the second term by ${g}$ too."), (f"{g}*({a}*x + ({-b}))", "Check the sign inside the brackets.")],
                      [f"What's the biggest number that divides ${g * a}$ and ${g * abs(b)}$?", f"Pull out ${g}$."],
                      f"${g}{bi(a, b)}$.", form="factored")
    if level == 3:
        return p.expr(s, 3, f"Factor ${poly((g * a, 'x^2'), (g * b, 'x'))}$ completely.", f"{g}*x*{sbi(a, b)}", f"{g * a}*x**2 + ({g * b})*x",
                      [(f"{g}*x*({a}*x + ({g * b}))", f"Divide the second number by ${g}$ too."), (f"{g}*x*({a}*x + ({-b}))", "Check the sign inside the brackets.")],
                      [f"Numbers share ${g}$; letters share one $x$.", f"Pull out ${g}x$."], f"${g}x{bi(a, b)}$.", form="factored")
    return p.expr(s, 4, f"Factor ${poly((g * a, 'x^3'), (g * b, 'x^2'))}$ completely.", f"{g}*x**2*{sbi(a, b)}", f"{g * a}*x**3 + ({g * b})*x**2",
                  [(f"{g}*x**2*({a}*x + ({g * b}))", f"Divide the second number by ${g}$ too."), (f"{g}*x**2*({a}*x + ({-b}))", "Check the sign inside the brackets.")],
                  [f"Numbers share ${g}$; the smallest power of $x$ is $x^2$.", f"Pull out ${g}x^2$."], f"${g}x^2{bi(a, b)}$.", form="factored")


def fac_tri(p, r, level):
    s = "factor-trinomials"
    m, n = r.randint(1, 9), r.randint(1, 9)
    if level == 2:
        m, n = -m, -n
    if level == 3:
        m = -m
    k = r.randint(2, 5) if level == 4 else 1
    if level == 4:
        m, n = r.choice([(m, n), (-m, n), (-m, -n)])
    if m == n or m + n == 0:
        return False
    b, c = m + n, m * n
    q = quad(k, k * b, k * c)
    first = [f"Pull out ${k}$ first: ${k}({quad(1, b, c)})$."] if k > 1 else []
    return p.expr(s, level, f"Factor ${q}${' completely' if k > 1 else ''}.", (f"{k}*" if k > 1 else "") + f"{sbi(1, m)}*{sbi(1, n)}", squad(k, k * b, k * c),
                  [((f"{k}*" if k > 1 else "") + f"(x + ({-m}))*(x + ({-n}))", f"Those add to ${-b}$. Check the signs."),
                   *([(f"{sbi(1, m)}*{sbi(1, n)}", f"Don't drop the ${k}$.")] if k > 1 else [(f"(x + 1)*(x + ({c}))", f"Those multiply to ${c}$ but add to ${1 + c}$.")])],
                  [*first, f"Multiply to ${c}$, add to ${b}$.", *([] if first else [f"One of the numbers is ${m}$."])],
                  f"${m} \\cdot {n if n > 0 else f'({n})'} = {c}$ and ${m} {'+' if n > 0 else '-'} {abs(n)} = {b}$, so ${k if k > 1 else ''}{bi(1, m)}{bi(1, n)}$.", form="factored")


def fac_dos(p, r, level):
    from math import gcd

    s = "difference-of-squares"
    b = r.randint(2, 12)
    if level == 1:
        return p.expr(s, 1, f"Factor $x^2 - {b * b}$.", f"(x + {b})*(x - {b})", f"x**2 - {b * b}",
                      [(f"(x - {b})**2", "One plus, one minus."), (f"(x + {b})**2", "One plus, one minus.")],
                      [f"What squared is ${b * b}$?", "One bracket with plus, one with minus."], f"${b * b} = {b}^2$, so $(x + {b})(x - {b})$.", form="factored")
    if level == 2:
        sg = r.choice([1, -1])
        return p.expr(s, 2, f"Factor ${quad(1, 2 * sg * b, b * b)}$.", f"(x {'+' if sg > 0 else '-'} {b})**2", squad(1, 2 * sg * b, b * b),
                      [(f"(x + {b})*(x - {b})", "That has no middle term."), (f"(x {'-' if sg > 0 else '+'} {b})**2", "Check the sign of the middle.")],
                      [f"${b * b} = {b}^2$ and ${2 * b} = 2 \\cdot {b}$.", "It's a perfect square."], f"${bi(1, sg * b)}^2$.", form="factored")
    a = r.randint(2, 9)
    if level == 3:
        if gcd(a, b) != 1:
            return False
        return p.expr(s, 3, f"Factor ${a * a}x^2 - {b * b}$.", f"({a}*x + {b})*({a}*x - {b})", f"{a * a}*x**2 - {b * b}",
                      [(f"({a}*x - {b})**2", "One plus, one minus."), (f"({a * a}*x + {b})*({a * a}*x - {b})", f"$({a * a}x)^2$ is too big. What squared is ${a * a}x^2$?")],
                      [f"${a * a}x^2 = ({a}x)^2$.", f"${b * b} = {b}^2$."], f"$({a}x + {b})({a}x - {b})$.", form="factored")
    k = r.randint(2, 6)
    return p.expr(s, 4, f"Factor ${k}x^2 - {k * b * b}$ completely.", f"{k}*(x + {b})*(x - {b})", f"{k}*x**2 - {k * b * b}",
                  [(f"(x + {b})*(x - {b})", f"Don't drop the ${k}$."), (f"{k}*(x - {b})**2", "One plus, one minus.")],
                  [f"Pull out ${k}$ first.", f"$x^2 - {b * b}$ is a difference of squares."], f"${k}(x^2 - {b * b}) = {k}(x + {b})(x - {b})$.", form="factored")


def fac_lead(p, r, level):
    from math import gcd

    s = "factor-leading-coefficient"
    a = r.choice([2, 3]) if level < 3 else r.choice([2, 3, 4, 5])
    d = 1 if level < 4 else r.choice([1, 2, 3])
    m, n = nz(r, -7, 7), nz(r, -7, 7)
    if level == 1:
        m, n = abs(m) % 5 + 1, abs(n) % 5 + 1
    if level == 2 and not (m < 0 and n < 0):
        return False
    if level >= 3 and m * n > 0:
        return False
    if gcd(a, abs(m)) != 1 or gcd(d, abs(n)) != 1 or a * n + m * d == 0:
        return False
    A, B, C = a * d, a * n + m * d, m * n
    return p.expr(s, level, f"Factor ${quad(A, B, C)}$.", f"{sbi(a, m)}*{sbi(d, n)}", squad(A, B, C),
                  [(f"({a}*x + ({-m}))*({d}*x + ({-n}))", f"That gives a middle of ${poly((-B, 'x'))}$."),
                   (f"({a}*x + ({n}))*({d}*x + ({m}))", f"That gives a middle of ${poly((a * m + n * d, 'x'))}$.")],
                  [f"Multiply to ${A} \\cdot {C if C > 0 else f'({C})'} = {A * C}$, add to ${B}$.", f"Those are ${a * n}$ and ${m * d}$."],
                  f"Split the middle: ${poly((A, 'x^2'), (a * n, 'x'), (m * d, 'x'), (C, ''))}$. That's ${bi(a, m)}{bi(d, n)}$.", form="factored")


def fac_solve(p, r, level):
    s = "solve-by-factoring"
    m, n = nz(r, -9, 9), nz(r, -9, 9)
    if m == n or m + n == 0:
        return False
    lo, hi = min(m, n), max(m, n)
    b, c = -(m + n), m * n
    pick = r.choice([0, 1])
    want, other, word = (lo, hi, "smaller") if pick == 0 else (hi, lo, "larger")
    if level == 1:
        return p.num(s, 1, f"Solve ${bi(1, -m)}{bi(1, -n)} = 0$. What is the {word} solution?", want, f"solve((x + ({-m}))*(x + ({-n})), x)[{pick}]",
                     [(other, f"That's the other one. Which is {word}?"), (-want, "Set the bracket to $0$ and solve: the sign flips.")],
                     ["One of the brackets must be $0$.", f"${poly((1, 'x'), (-want, ''))} = 0$."], f"$x = {m}$ or $x = {n}$. The {word} is ${want}$.")
    if level == 2:
        return p.num(s, 2, f"Solve ${quad(1, b, c)} = 0$. What is the {word} solution?", want, f"solve({squad(1, b, c)}, x)[{pick}]",
                     [(other, f"That's the other one. Which is {word}?"), (-want, "Set the bracket to $0$ and solve: the sign flips.")],
                     [f"Factor: multiply to ${c}$, add to ${b}$.", f"${bi(1, -m)}{bi(1, -n)} = 0$."], f"${bi(1, -m)}{bi(1, -n)} = 0$, so $x = {m}$ or $x = {n}$. The {word} is ${want}$.")
    if level == 3:
        if c > 0:
            return False
        return p.num(s, 3, f"Solve $x^2 {'+' if b > 0 else '-'} {abs(b)}x = {-c}$. What is the positive solution?", hi, f"solve(Eq(x**2 + ({b})*x, {-c}), x)[1]",
                     [(lo, "That's the negative one."), (-lo, "Set the bracket to $0$ and solve: the sign flips.")],
                     [f"Make one side $0$: ${quad(1, b, c)} = 0$.", f"Multiply to ${c}$, add to ${b}$."], f"${bi(1, -m)}{bi(1, -n)} = 0$, so $x = {m}$ or $x = {n}$. The positive one is ${hi}$.")
    w, k = r.randint(3, 12), r.randint(1, 8)
    return p.num(s, 4, f"A rectangle is ${k}$ cm longer than it is wide. Its area is ${w * (w + k)}$ cm². How wide is it, in cm?", w,
                 f"solve(Eq(x*(x + {k}), {w * (w + k)}), x)[1]",
                 [(w + k, "That's the length."), (-(w + k), "A width can't be negative.")],
                 [f"$x(x + {k}) = {w * (w + k)}$. Expand and make one side $0$.", f"${quad(1, k, -w * (w + k))} = 0$."],
                 f"${bi(1, w + k)}{bi(1, -w)} = 0$, and a width can't be negative, so $x = {w}$.")


GENERATORS_A2 = [powers_mul_div, powers_pow, powers_neg, poly_add, poly_mul, poly_special, fac_gcf, fac_tri, fac_dos, fac_lead, fac_solve]
