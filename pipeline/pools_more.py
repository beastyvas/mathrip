"""Review-problem templates for units 2-6 (expressions, equations, inequalities, graphing,
systems). Imported by pools_src.py; every answer is computed here and re-checked
independently by SymPy in verify.py (most items carry an equation verify re-solves, or a
sympy expression built from the problem's numbers, not from the answer).
"""
from __future__ import annotations

import random
from fractions import Fraction as F

import sympy as sp


def poly(*terms: tuple[int, str]) -> str:
    """LaTeX for a sum of terms [(coef, var)], skipping zeros: poly((3,'x'),(-2,'')) -> 3x - 2."""
    out = ""
    for c, v in terms:
        if c == 0:
            continue
        mag = abs(c)
        body = (v if mag == 1 else f"{mag}{v}") if v else str(mag)
        if not out:
            out = ("-" if c < 0 else "") + body
        else:
            out += (" - " if c < 0 else " + ") + body
    return out or "0"


def spoly(*terms: tuple[int, str]) -> str:
    """SymPy syntax for the same sum."""
    parts = [f"({c})*{v}" if v else f"({c})" for c, v in terms if c]
    return " + ".join(parts) or "0"


def n(v) -> str:
    return f"({v})" if v < 0 else str(v)


def fr(v: F) -> str:
    """Answer text for a Fraction: '3' or '-2/3'."""
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def ftex(v: F) -> str:
    if v.denominator == 1:
        return str(v.numerator)
    sign = "-" if v < 0 else ""
    return f"{sign}\\frac{{{abs(v.numerator)}}}{{{v.denominator}}}"


def nz(r: random.Random, lo: int, hi: int) -> int:
    while True:
        v = r.randint(lo, hi)
        if v:
            return v


def nzo(r: random.Random, lo: int, hi: int) -> int:
    """Nonzero and not +-1, so coefficients are visible."""
    while True:
        v = r.randint(lo, hi)
        if abs(v) > 1:
            return v


# ======================= Unit 2: expressions =======================

def var_expr(p, r, level):
    s = "variables-expressions"
    if level == 1:
        k = r.randint(2, 15)
        word, val, wrong = r.choice([
            ("increased by", f"x + {k}", [(f"{k}*x", "“Increased by” means add.")]),
            ("decreased by", f"x - {k}", [(f"{k} - x", "Start from the number and take away.")]),
            ("multiplied by", f"{k}*x", [(f"x + {k}", "“Multiplied by” means times.")]),
        ])
        return p.expr(s, 1, f"Write an expression for: a number $x$ {word} ${k}$.", val, val, wrong,
                      ["Let $x$ be the number.", f"Translate “{word}” into an operation."],
                      f"A number {word} ${k}$ is ${sp.latex(sp.sympify(val))}$.")
    if level == 2:
        a, b = r.randint(2, 9), r.randint(1, 12)
        val = f"{a}*x - {b}"
        return p.expr(s, 2, f"Write an expression for: ${b}$ less than ${a}$ times a number $x$.", val, val,
                      [(f"{b} - {a}*x", f"“${b}$ less than” takes ${b}$ away from the product."),
                       (f"{a}*(x - {b})", "Multiply first, then subtract.")],
                      [f"${a}$ times a number is ${a}x$.", f"Then take away ${b}$."],
                      f"${a}x - {b}$.")
    if level == 3:
        fee, rate = r.randint(2, 15), r.randint(2, 9)
        thing, plural = r.choice([("hour of bike rental", "hours"), ("game", "games"), ("ride", "rides"), ("mile driven", "miles")])
        val = f"{rate}*x + {fee}"
        return p.expr(s, 3, f"A shop charges ${fee}$ dollars up front plus ${rate}$ dollars for each {thing}. Write the cost of $x$ {plural}.",
                      val, val,
                      [(f"{fee}*x + {rate}", f"The ${fee}$ is paid once; the ${rate}$ repeats."),
                       (f"{fee + rate}*x", "Only the per-item price multiplies $x$.")],
                      [f"Each one costs ${rate}$, so $x$ of them cost ${rate}x$.", f"Add the one-time ${fee}$."],
                      f"${rate}x + {fee}$.")
    a, b = r.randint(2, 6), r.randint(1, 9)
    val = f"{a}*(x + {b})"
    return p.expr(s, 4, f"Write an expression for: ${a}$ times the sum of a number $x$ and ${b}$.", val, val,
                  [(f"{a}*x + {b}", "Add first: the sum is in brackets, then multiply."),
                   (f"x + {a * b}", "All of the sum is multiplied, including $x$.")],
                  [f"The sum is $(x + {b})$.", f"Multiply it by ${a}$."],
                  f"${a}(x + {b})$, which equals ${a}x + {a * b}$.")


def evaluate(p, r, level):
    s = "evaluate-expressions"
    if level == 1:
        a, b, x = r.randint(2, 9), r.randint(1, 15), r.randint(2, 9)
        v = a * x + b
        return p.num(s, 1, f"If $x = {x}$, what is ${a}x + {b}$?", v, f"{a}*{x} + {b}",
                     [(a * (x + b), "Multiply first, then add."), (int(f"{a}{x}") + b, f"${a}x$ means ${a} \\times x$.")],
                     [f"Replace $x$ with ${x}$.", f"${a}({x}) = {a * x}$."],
                     f"${a}({x}) + {b} = {a * x} + {b} = {v}$.")
    if level == 2:
        x, b = r.randint(-6, -2), r.randint(1, 9)
        v = x * x - b
        return p.num(s, 2, f"If $x = {x}$, what is $x^2 - {b}$?", v, f"({x})**2 - {b}",
                     [(-x * x - b, "Square the whole negative: $(" + str(x) + ")^2$ is positive."),
                      (2 * x - b, "$x^2$ means $x$ times $x$, not $2x$.")],
                     [f"$({x})^2 = ({x})({x})$.", "Two negatives make a positive."],
                     f"$({x})^2 - {b} = {x * x} - {b} = {v}$.")
    if level == 3:
        a, b = r.randint(2, 6), nzo(r, -5, 5)
        x, y = nz(r, -5, 5), nz(r, -5, 5)
        v = a * x - b * y
        return p.num(s, 3, f"If $x = {x}$ and $y = {y}$, what is ${poly((a, 'x'), (-b, 'y'))}$?",
                     v, f"{a}*({x}) - ({b})*({y})",
                     [(a * x + b * y, "Watch the sign in front of the $y$ term."), (-v, "Recheck each sign as you substitute.")],
                     ["Put each value in brackets.", f"${a}({x}) = {a * x}$."],
                     f"${a}({x}) {'-' if b > 0 else '+'} {abs(b)}({y}) = {a * x} {'-' if b * y >= 0 else '+'} {abs(b * y)} = {v}$.")
    l, w = r.randint(3, 15), r.randint(2, 12)
    v = 2 * l + 2 * w
    return p.num(s, 4, f"The perimeter of a rectangle is $P = 2l + 2w$. Find $P$ when $l = {l}$ and $w = {w}$.", v, f"2*{l} + 2*{w}",
                 [(l * w, "That's the area. Perimeter adds the sides."), (l + w, "Each side length is used twice.")],
                 [f"$2l = 2({l})$ and $2w = 2({w})$.", "Add them."],
                 f"$2({l}) + 2({w}) = {2 * l} + {2 * w} = {v}$.")


def combine(p, r, level):
    s = "combine-like-terms"
    if level == 1:
        a, b = nz(r, -9, 12), nz(r, -9, 12)
        if a + b == 0:
            b += 1
        val = spoly((a + b, "x"))
        return p.expr(s, 1, f"Simplify ${poly((a, 'x'), (b, 'x'))}$.", val, f"{a}*x + ({b})*x",
                      [(spoly((a * b, "x")), "Like terms add their coefficients; they don't multiply."),
                       (spoly((a + b, "x**2")), "Adding $x$ terms keeps $x$; it doesn't square it.")],
                      ["Both terms have $x$, so they are like terms.", f"Add the coefficients: ${a} + {n(b)}$."],
                      f"${a} + {n(b)} = {a + b}$, so the result is ${poly((a + b, 'x'))}$.", form="simplified")
    if level == 2:
        a, c = nz(r, 2, 9), nz(r, -6, 8)
        b, d = nz(r, -9, 9), nz(r, -9, 9)
        if a + c == 0 or b + d == 0:
            return False
        val = spoly((a + c, "x"), (b + d, ""))
        return p.expr(s, 2, f"Simplify ${poly((a, 'x'), (b, ''), (c, 'x'), (d, ''))}$.", val, f"{a}*x + ({b}) + ({c})*x + ({d})",
                      [(f"{a + b + c + d}*x", "Numbers and $x$ terms are not like terms."),
                       (spoly((a + c, "x"), (b - d, "")), "Keep each sign with the term after it.")],
                      ["Group the $x$ terms and the plain numbers.", f"$x$ terms: ${a} + {n(c)} = {a + c}$."],
                      f"$x$ terms make ${poly((a + c, 'x'))}$ and numbers make ${b + d}$: ${poly((a + c, 'x'), (b + d, ''))}$.", form="simplified")
    if level == 3:
        a, b, c, d = nz(r, 2, 9), nz(r, 2, 9), nz(r, 1, 7), nz(r, -6, 6)
        if a - c == 0 or b + d == 0:
            return False
        val = spoly((a - c, "x"), (b + d, "y"))
        return p.expr(s, 3, f"Simplify ${poly((a, 'x'), (b, 'y'), (-c, 'x'), (d, 'y'))}$.", val, f"{a}*x + {b}*y - {c}*x + ({d})*y",
                      [(spoly((a + c, "x"), (b + d, "y")), f"The ${c}x$ is subtracted."),
                       (spoly((a - c + b + d, "x")), "$x$ and $y$ terms can't be combined.")],
                      ["Combine $x$ with $x$ and $y$ with $y$.", f"${a}x - {c}x = {a - c}x$."],
                      f"${poly((a - c, 'x'))}$ and ${poly((b + d, 'y'))}$ give ${poly((a - c, 'x'), (b + d, 'y'))}$.", form="simplified")
    a, b, c, d = r.randint(2, 6), r.randint(1, 9), r.randint(1, 5), r.randint(1, 9)
    val = spoly((2 * (a + c), "x"), (2 * (b + d), ""))
    return p.expr(s, 4, f"A rectangle has length ${poly((a, 'x'), (b, ''))}$ and width ${poly((c, 'x'), (d, ''))}$. Write its perimeter in simplest form.",
                  val, f"2*({a}*x + {b}) + 2*({c}*x + {d})",
                  [(spoly((a + c, "x"), (b + d, "")), "That's only half the perimeter: there are two lengths and two widths."),
                   (spoly((a * c, "x**2"), (a * d + b * c, "x"), (b * d, "")), "That's the area. Perimeter adds the sides.")],
                  ["Perimeter $= 2 \\times$ length $+ 2 \\times$ width.", f"Length plus width is ${poly((a + c, 'x'), (b + d, ''))}$."],
                  f"$2({poly((a + c, 'x'), (b + d, ''))}) = {poly((2 * (a + c), 'x'), (2 * (b + d), ''))}$.", form="simplified")


def distribute(p, r, level):
    s = "distributive-property"
    if level == 1:
        a, b = r.randint(2, 9), nz(r, -9, 9)
        val = spoly((a, "x"), (a * b, ""))
        return p.expr(s, 1, f"Expand ${a}({poly((1, 'x'), (b, ''))})$.", val, f"{a}*(x + ({b}))",
                      [(spoly((a, "x"), (b, "")), f"Multiply both terms by ${a}$, not just $x$.")],
                      [f"Multiply ${a}$ by $x$.", f"Then ${a}$ by ${b}$."],
                      f"${a} \\cdot x + {a} \\cdot {n(b)} = {poly((a, 'x'), (a * b, ''))}$.", form="expanded")
    if level == 2:
        a, b = r.randint(2, 8), nz(r, -9, 9)
        val = spoly((-a, "x"), (-a * b, ""))
        return p.expr(s, 2, f"Expand $-{a}({poly((1, 'x'), (b, ''))})$.", val, f"-{a}*(x + ({b}))",
                      [(spoly((-a, "x"), (a * b, "")), "The negative multiplies the second term too."),
                       (spoly((a, "x"), (a * b, "")), f"Multiply by $-{a}$, sign included.")],
                      [f"Multiply each term by $-{a}$.", f"$-{a} \\cdot {n(b)} = {-a * b}$."],
                      f"$-{a}x {'+' if -a * b > 0 else '-'} {abs(a * b)}$.", form="expanded")
    if level == 3:
        a, b, c, d = r.randint(2, 6), r.randint(2, 6), nz(r, -9, 9), r.randint(1, 12)
        if a * c - d == 0:
            return False
        val = spoly((a * b, "x"), (a * c - d, ""))
        return p.expr(s, 3, f"Expand and simplify ${a}({poly((b, 'x'), (c, ''))}) - {d}$.", val, f"{a}*({b}*x + ({c})) - {d}",
                      [(spoly((a * b, "x"), (c - d, "")), f"Multiply both terms in the brackets by ${a}$."),
                       (spoly((a * b, "x"), (a * (c - d), "")), f"The $-{d}$ is outside the brackets.")],
                      [f"${a} \\cdot {b}x = {a * b}x$ and ${a} \\cdot {n(c)} = {a * c}$.", f"Then subtract ${d}$."],
                      f"${poly((a * b, 'x'), (a * c, ''))} - {d} = {poly((a * b, 'x'), (a * c - d, ''))}$.", form="expanded")
    a, b, c, d = r.randint(2, 6), nz(r, -6, 6), r.randint(2, 6), nz(r, -6, 6)
    if a * b + c * d == 0:
        return False
    val = spoly((a + c, "x"), (a * b + c * d, ""))
    return p.expr(s, 4, f"Expand and simplify ${a}({poly((1, 'x'), (b, ''))}) + {c}({poly((1, 'x'), (d, ''))})$.", val,
                  f"{a}*(x + ({b})) + {c}*(x + ({d}))",
                  [(spoly((a + c, "x"), (b + d, "")), "Multiply each number into its own brackets first."),
                   (spoly((a * c, "x"), (a * b + c * d, "")), "The $x$ terms add: $" + f"{a}x + {c}x" + "$.")],
                  [f"First ${a}x {'+' if a * b > 0 else '-'} {abs(a * b)}$.", f"Then ${c}x {'+' if c * d > 0 else '-'} {abs(c * d)}$; combine."],
                  f"${poly((a, 'x'), (a * b, ''), (c, 'x'), (c * d, ''))} = {poly((a + c, 'x'), (a * b + c * d, ''))}$", form="expanded")


def simplify_expr(p, r, level):
    s = "simplify-expressions"
    if level == 1:
        a, b, c = r.randint(2, 6), r.randint(1, 9), nz(r, -6, 7)
        if a + c == 0:
            return False
        val = spoly((a + c, "x"), (a * b, ""))
        return p.expr(s, 1, f"Simplify ${a}(x + {b}) {'+' if c > 0 else '-'} {abs(c) if abs(c) != 1 else ''}x$.", val, f"{a}*(x + {b}) + ({c})*x",
                      [(spoly((a + c, "x"), (b, "")), f"Distribute ${a}$ to the ${b}$ as well."),
                       (spoly((a + c + a * b, "x")), "Numbers and $x$ terms don't combine.")],
                      [f"Distribute: ${a}x + {a * b}$.", "Combine the $x$ terms."],
                      f"${a}x + {a * b} {'+' if c > 0 else '-'} {abs(c)}x = {poly((a + c, 'x'), (a * b, ''))}$.", form="simplified")
    if level == 2:
        a, b, c, d = r.randint(2, 7), r.randint(1, 8), r.randint(2, 5), r.randint(1, 8)
        if a - c == 0:
            return False
        val = spoly((a - c, "x"), (a * b + c * d, ""))
        return p.expr(s, 2, f"Simplify ${a}(x + {b}) - {c}(x - {d})$.", val, f"{a}*(x + {b}) - {c}*(x - {d})",
                      [(spoly((a - c, "x"), (a * b - c * d, "")), f"$-{c} \\times (-{d})$ is positive."),
                       (spoly((a + c, "x"), (a * b + c * d, "")), f"The ${c}x$ is subtracted.")],
                      [f"Distribute ${a}$, then distribute $-{c}$.", f"$-{c}(x - {d}) = -{c}x + {c * d}$."],
                      f"${a}x + {a * b} - {c}x + {c * d} = {poly((a - c, 'x'), (a * b + c * d, ''))}$.", form="simplified")
    if level == 3:
        a, b, c = r.randint(5, 12), r.randint(1, 4), r.randint(1, 9)
        val = spoly((a - b, "x"), (c, ""))
        return p.expr(s, 3, f"Simplify ${a}x - ({b if b != 1 else ''}x - {c})$.", val, f"{a}*x - ({b}*x - {c})",
                      [(spoly((a - b, "x"), (-c, "")), "The minus sign flips every term inside the brackets."),
                       (spoly((a + b, "x"), (-c, "")), "Subtract the $x$ term and flip the sign of the number.")],
                      ["A minus before brackets is $-1$ times everything inside.", f"$-({b}x - {c}) = -{b}x + {c}$."],
                      f"${a}x - {b}x + {c} = {poly((a - b, 'x'), (c, ''))}$.", form="simplified")
    a, b, c = r.randint(2, 5), r.randint(1, 6), r.randint(2, 4)
    val = spoly((c * a, "x"), (c * b + 2 * a, ""))
    return p.expr(s, 4, f"Simplify ${c}({a}x + {b}) + 2 \\cdot {a}$.", val, f"{c}*({a}*x + {b}) + 2*{a}",
                  [(spoly((c * a, "x"), (b + 2 * a, "")), f"Multiply the ${b}$ by ${c}$ too."),
                   (spoly((c * a + c * b + 2 * a, "x")), "Plain numbers can't join an $x$ term.")],
                  [f"Distribute ${c}$.", f"Then add $2 \\cdot {a} = {2 * a}$."],
                  f"${c * a}x + {c * b} + {2 * a} = {poly((c * a, 'x'), (c * b + 2 * a, ''))}$.", form="simplified")


# ======================= Unit 3: equations =======================

def one_add(p, r, level):
    s = "one-step-add-subtract"
    if level == 1:
        a, x = r.randint(2, 20), r.randint(1, 20)
        return p.num(s, 1, f"Solve $x + {a} = {x + a}$.", x, f"{x + a} - {a}",
                     [(x + 2 * a, f"Undo $+{a}$ by subtracting ${a}$.")],
                     [f"What undoes adding ${a}$?", f"Subtract ${a}$ from both sides."],
                     f"$x = {x + a} - {a} = {x}$.", equation=f"x + {a} - ({x + a})")
    if level == 2:
        a, x = r.randint(2, 15), nz(r, -15, 15)
        return p.num(s, 2, f"Solve $x - {a} = {x - a}$.", x, f"{x - a} + {a}",
                     [(x - 2 * a, f"Undo $-{a}$ by adding ${a}$.")],
                     [f"What undoes subtracting ${a}$?", f"Add ${a}$ to both sides."],
                     f"$x = {x - a} + {a} = {x}$.", equation=f"x - {a} - ({x - a})")
    if level == 3:
        a, x = nz(r, -12, -2), nz(r, -12, 12)
        return p.num(s, 3, f"Solve ${a} + x = {a + x}$.", x, f"{a + x} - ({a})",
                     [(a + x + a, f"Subtract ${a}$: that means adding ${-a}$.")],
                     [f"Subtract ${a}$ from both sides.", f"${a + x} - ({a}) = {a + x} + {-a}$."],
                     f"$x = {a + x} - ({a}) = {x}$.", equation=f"{a} + x - ({a + x})")
    have, spent = r.randint(20, 90), r.randint(5, 40)
    return p.num(s, 4, f"After spending ${spent}$ dollars, Sam has ${have}$ dollars left. Solving $x - {spent} = {have}$, how much did Sam start with?",
                 have + spent, f"{have} + {spent}",
                 [(have - spent, "Sam had more before spending, so add the money back.")],
                 ["Undo the spending.", f"Add ${spent}$ to both sides."],
                 f"$x = {have} + {spent} = {have + spent}$ dollars.", equation=f"x - {spent} - {have}")


def one_mul(p, r, level):
    s = "one-step-multiply-divide"
    if level == 1:
        a, x = r.randint(2, 12), r.randint(2, 12)
        return p.num(s, 1, f"Solve ${a}x = {a * x}$.", x, f"{a * x}/{a}",
                     [(a * x - a, f"${a}x$ means ${a}$ times $x$: divide, don't subtract."), (a * a * x, "Divide to undo multiplying.")],
                     [f"What undoes multiplying by ${a}$?", f"Divide both sides by ${a}$."],
                     f"$x = {a * x} \\div {a} = {x}$.", equation=f"{a}*x - {a * x}")
    if level == 2:
        a, q = r.randint(2, 9), nz(r, -9, 9)
        return p.num(s, 2, f"Solve $\\frac{{x}}{{{a}}} = {q}$.", a * q, f"{q}*{a}",
                     [(F(q, a), "Multiply both sides by the denominator.") if q % a else (q + a, "Multiply to undo dividing.")],
                     [f"$x$ is divided by ${a}$.", f"Multiply both sides by ${a}$."],
                     f"$x = {q} \\times {a} = {a * q}$.", equation=f"x/{a} - ({q})")
    if level == 3:
        a, x = r.randint(-9, -2), nz(r, -10, 10)
        return p.num(s, 3, f"Solve ${a}x = {a * x}$.", x, f"{a * x}/({a})",
                     [(-x, f"Dividing by ${a}$ changes the sign.")],
                     [f"Divide both sides by ${a}$.", "Watch the sign."],
                     f"$x = {a * x} \\div ({a}) = {x}$.", equation=f"{a}*x - ({a * x})")
    k, each = r.randint(3, 9), r.randint(3, 15)
    return p.num(s, 4, f"${k}$ friends split a bill equally and each pays ${each}$ dollars. Solving $\\frac{{x}}{{{k}}} = {each}$, what was the bill?",
                 k * each, f"{k}*{each}",
                 [(each, "That's one share. The bill is all the shares together."), (k + each, "Multiply the shares, don't add.")],
                 [f"Multiply both sides by ${k}$.", f"${each} \\times {k}$."],
                 f"$x = {each} \\times {k} = {k * each}$ dollars.", equation=f"x/{k} - {each}")


def two_step(p, r, level):
    s = "two-step-equations"
    if level == 1:
        a, b, x = r.randint(2, 9), r.randint(1, 15), r.randint(1, 10)
        c = a * x + b
        return p.num(s, 1, f"Solve ${a}x + {b} = {c}$.", x, f"({c} - {b})/{a}",
                     [(F(c + b, a), f"Subtract ${b}$ first, don't add it."), (c - b, f"After subtracting, divide by ${a}$.")],
                     [f"Subtract ${b}$ from both sides.", f"Then divide by ${a}$."],
                     f"${a}x = {c - b}$, so $x = {x}$.", equation=f"{a}*x + {b} - {c}")
    if level == 2:
        a, b, x = r.randint(2, 9), r.randint(1, 12), nz(r, -9, 9)
        c = a * x - b
        return p.num(s, 2, f"Solve ${a}x - {b} = {c}$.", x, f"({c} + {b})/{a}",
                     [(F(c - b, a), f"Add ${b}$ to undo the subtraction.")],
                     [f"Add ${b}$ to both sides.", f"Then divide by ${a}$."],
                     f"${a}x = {c + b}$, so $x = {x}$.", equation=f"{a}*x - {b} - ({c})")
    if level == 3:
        a, b, x = r.randint(-8, -2), nz(r, -12, 12), nz(r, -9, 9)
        c = a * x + b
        return p.num(s, 3, f"Solve ${poly((a, 'x'), (b, ''))} = {c}$.", x, f"({c} - ({b}))/({a})",
                     [(-x, f"Dividing by ${a}$ flips the sign."), (F(c + b, a), "Move the constant with the opposite operation.")],
                     ["Undo the constant first.", f"Then divide by ${a}$."],
                     f"${a}x = {c - b}$, so $x = {x}$.", equation=f"{a}*x + ({b}) - ({c})")
    fee, rate, x = r.randint(10, 40), r.randint(5, 15), r.randint(2, 9)
    total = fee + rate * x
    return p.num(s, 4, f"A gym charges ${fee}$ dollars to join plus ${rate}$ dollars per class. You paid ${total}$ dollars. How many classes did you take?",
                 x, f"({total} - {fee})/{rate}",
                 [(F(total, rate), f"Take out the ${fee}$ joining fee first."), (total - fee, f"That's what the classes cost; divide by ${rate}$.")],
                 [f"Write ${rate}x + {fee} = {total}$.", f"Subtract ${fee}$, then divide by ${rate}$."],
                 f"${rate}x = {total - fee}$, so $x = {x}$ classes.", equation=f"{rate}*x + {fee} - {total}")


def multi_step(p, r, level):
    s = "multi-step-equations"
    if level == 1:
        a, b, x = r.randint(2, 7), nz(r, -8, 8), nz(r, -8, 8)
        c = a * (x + b)
        return p.num(s, 1, f"Solve ${a}({poly((1, 'x'), (b, ''))}) = {c}$.", x, f"{c}/{a} - ({b})",
                     [(F(c, a) + b, "Undo the brackets: subtract the number inside after dividing."), (F(c - b, a), f"Divide by ${a}$ first, or distribute.")],
                     [f"Divide both sides by ${a}$.", f"Then undo the ${b:+d}$."],
                     f"$x {'+' if b > 0 else '-'} {abs(b)} = {c // a}$, so $x = {x}$.", equation=f"{a}*(x + ({b})) - ({c})")
    if level == 2:
        a, c, b, x = r.randint(2, 7), r.randint(1, 6), nz(r, -10, 10), nz(r, -8, 8)
        d = (a + c) * x + b
        return p.num(s, 2, f"Solve ${poly((a, 'x'), (b, ''), (c, 'x'))} = {d}$.", x, f"({d} - ({b}))/({a} + {c})",
                     [(F(d - b, a), f"Combine ${a}x$ and ${c}x$ first."), (F(d + b, a + c), "Move the constant with the opposite sign.")],
                     ["Combine like terms on the left.", f"${a}x + {c}x = {a + c}x$."],
                     f"${a + c}x {'+' if b > 0 else '-'} {abs(b)} = {d}$, so $x = {x}$.", equation=f"{a}*x + ({b}) + {c}*x - ({d})")
    if level == 3:
        a, b, c, x = r.randint(2, 6), nz(r, -6, 6), r.randint(1, 12), nz(r, -8, 8)
        d = a * (x + b) - c
        return p.num(s, 3, f"Solve ${a}({poly((1, 'x'), (b, ''))}) - {c} = {d}$.", x, f"({d} + {c})/{a} - ({b})",
                     [(F(d - c, a) - b, f"Add ${c}$, don't subtract it."), (F(d + c, a), f"Then undo the ${b:+d}$ inside.")],
                     [f"Add ${c}$ to both sides.", f"Then divide by ${a}$ and undo the ${b:+d}$."],
                     f"${a}(x {'+' if b > 0 else '-'} {abs(b)}) = {d + c}$, so $x = {x}$.", equation=f"{a}*(x + ({b})) - {c} - ({d})")
    w = r.randint(3, 12)
    extra = r.randint(2, 8)
    per = 2 * (w + extra) + 2 * w
    return p.num(s, 4, f"A rectangle is ${extra}$ cm longer than it is wide, and its perimeter is ${per}$ cm. How wide is it, in cm?", w,
                 f"({per} - 2*{extra})/4",
                 [(w + extra, "That's the length. The width is the shorter side."), (F(per - extra, 4), f"The ${extra}$ is counted twice in the perimeter.")],
                 [f"Width $x$, length $x + {extra}$.", f"$2x + 2(x + {extra}) = {per}$."],
                 f"$4x + {2 * extra} = {per}$, so $x = {w}$.", equation=f"2*x + 2*(x + {extra}) - {per}")


def both_sides(p, r, level):
    s = "variables-both-sides"
    for _ in range(50):
        a, c = r.randint(2, 9), r.randint(1, 8)
        if level >= 2:
            c = nz(r, -6, 8)
        if a == c:
            continue
        x = nz(r, -9, 9) if level >= 2 else r.randint(1, 9)
        b = nz(r, -12, 12)
        d = (a - c) * x + b
        break
    else:
        return False
    if level <= 3:
        return p.num(s, level, f"Solve ${poly((a, 'x'), (b, ''))} = {poly((c, 'x'), (d, ''))}$.", x, f"({d} - ({b}))/({a} - ({c}))",
                     [(F(d - b, a + c), f"Subtract ${poly((c, 'x'))}$ from both sides; don't add it."), (F(d + b, a - c), "Move the constant with the opposite sign.")],
                     ["Get the $x$ terms on one side.", f"${a}x - {n(c)}x = {a - c}x$."],
                     f"${a - c}x = {d - b}$, so $x = {x}$.", equation=f"{a}*x + ({b}) - ({c}*x + ({d}))")
    f1, r1 = r.randint(20, 60), r.randint(2, 6)
    r2 = r1 + r.randint(2, 6)
    x = r.randint(3, 12)
    f2 = f1 + (r1 - r2) * x
    if f2 <= 0:
        return False
    return p.num(s, 4, f"Plan A costs ${f1}$ dollars plus ${r1}$ per month. Plan B costs ${f2}$ dollars plus ${r2}$ per month. After how many months do they cost the same?",
                 x, f"({f1} - {f2})/({r2} - {r1})",
                 [(F(f1 + f2, r1 + r2), "Set the costs equal, then subtract to collect terms.")],
                 [f"${f1} + {r1}x = {f2} + {r2}x$.", "Collect $x$ terms on one side."],
                 f"${f1 - f2} = {r2 - r1}x$, so $x = {x}$ months.", equation=f"{f1} + {r1}*x - ({f2} + {r2}*x)")


def literal(p, r, level):
    s = "literal-equations"
    if level == 1:
        a = r.randint(2, 15)
        if r.random() < 0.5:
            return p.expr(s, 1, f"Solve $x + {a} = y$ for $x$.", f"y - {a}", f"y - {a}",
                          [(f"y + {a}", f"Subtract ${a}$ to undo adding it.")],
                          [f"Undo $+{a}$.", f"Subtract ${a}$ from both sides."], f"$x = y - {a}$.")
        return p.expr(s, 1, f"Solve ${a}x = y$ for $x$.", f"y/{a}", f"y/{a}",
                      [(f"{a}*y", f"Divide by ${a}$ to undo multiplying."), (f"y - {a}", f"${a}x$ is multiplication.")],
                      [f"$x$ is multiplied by ${a}$.", f"Divide both sides by ${a}$."], f"$x = \\frac{{y}}{{{a}}}$.")
    if level == 2:
        a, b = r.randint(2, 9), nz(r, -12, 12)
        return p.expr(s, 2, f"Solve $y = {poly((a, 'x'), (b, ''))}$ for $x$.", f"(y - ({b}))/{a}", f"(y - ({b}))/{a}",
                      [(f"y/{a} - ({b})", f"Undo the ${b}$ before dividing by ${a}$."), (f"(y + ({b}))/{a}", "Move the constant with the opposite sign.")],
                      [f"Undo the constant: {'subtract' if b > 0 else 'add'} ${abs(b)}$.", f"Then divide by ${a}$."],
                      f"$x = \\frac{{y {'-' if b > 0 else '+'} {abs(b)}}}{{{a}}}$.")
    if level == 3:
        a, b, c = r.randint(2, 6), r.randint(2, 6), r.randint(6, 30)
        return p.expr(s, 3, f"Solve ${a}x + {b}y = {c}$ for $y$.", f"({c} - {a}*x)/{b}", f"({c} - {a}*x)/{b}",
                      [(f"({c} + {a}*x)/{b}", f"Subtract ${a}x$ from both sides."), (f"{c} - {a}*x", f"Divide everything by ${b}$.")],
                      [f"Move ${a}x$ to the right side.", f"Divide by ${b}$."],
                      f"${b}y = {c} - {a}x$, so $y = \\frac{{{c} - {a}x}}{{{b}}}$.")
    d, rate = r.randint(60, 400), r.choice([20, 30, 40, 50, 60])
    if d % rate:
        d = rate * r.randint(2, 7)
    return p.num(s, 4, f"Distance is $d = rt$. Solve for $t$ and find the time in hours to go ${d}$ km at ${rate}$ km/h.", d // rate, f"{d}/{rate}",
                 [(d * rate, "Divide the distance by the rate."), (d - rate, "$rt$ is multiplication; undo it by dividing.")],
                 ["$t = \\frac{d}{r}$.", f"${d} \\div {rate}$."],
                 f"$t = \\frac{{{d}}}{{{rate}}} = {d // rate}$ hours.", equation=f"{rate}*x - {d}")


# ======================= Unit 4: inequalities =======================

def ineq_notation(p, r, level):
    s = "inequality-notation"
    a = nz(r, -9, 9)
    if level == 1:
        sym, txt, v, wrong = r.choice([(">", "greater than", a + 1, a), ("\\ge", "greater than or equal to", a, a + 1)])
        return p.num(s, 1, f"What is the smallest integer $x$ with $x {sym} {a}$?", v, f"{a} + {1 if sym == '>' else 0}",
                     [(wrong, "Is the endpoint itself included? Check the symbol." if sym == ">" else "$\\ge$ includes the endpoint itself.")],
                     [f"$x$ must be {txt} ${a}$.", "Is the endpoint allowed?"],
                     f"The smallest integer {txt} ${a}$ is ${v}$.")
    if level == 2:
        sym, v, wrong = r.choice([("<", a - 1, a), ("\\le", a, a - 1)])
        return p.num(s, 2, f"What is the largest integer $x$ with $x {sym} {a}$?", v, f"{a} - {1 if sym == '<' else 0}",
                     [(wrong, "Check whether the endpoint is included.")],
                     ["Which side of the number line is shaded?", "Is the endpoint a closed or open dot?"],
                     f"The largest integer allowed is ${v}$.")
    if level == 3:
        lo, hi = sorted(r.sample(range(-8, 9), 2))
        if hi - lo < 2:
            return False
        lsym, rsym = r.choice([("<", "<"), ("<", "\\le"), ("\\le", "<"), ("\\le", "\\le")])
        first = lo + (1 if lsym == "<" else 0)
        last = hi - (1 if rsym == "<" else 0)
        v = last - first + 1
        return p.num(s, 3, f"How many integers satisfy ${lo} {lsym} x {rsym} {hi}$?", v, f"({last}) - ({first}) + 1",
                     [(hi - lo + 1, "Leave out an endpoint when its sign is strict."), (hi - lo, "Count the endpoints you include.")],
                     [f"The smallest integer allowed is ${first}$.", f"The largest is ${last}$."],
                     f"From ${first}$ to ${last}$ there are ${v}$ integers.")
    m = r.randint(12, 21)
    return p.num(s, 4, f"You must be at least ${m}$ years old to join. Writing $a \\ge {m}$, what is the youngest age allowed?", m, str(m),
                 [(m + 1, "“At least” includes the number itself.")],
                 ["“At least” means $\\ge$.", "Is the endpoint included?"],
                 f"$a \\ge {m}$ includes ${m}$, so the youngest is ${m}$.")


def solve_ineq(p, r, level):
    s = "solve-linear-inequalities"
    x0 = nz(r, -8, 8)
    if level == 1:
        a, b = r.randint(2, 9), nz(r, -10, 10)
        c = a * x0 + b
        return p.num(s, 1, f"Solve ${poly((a, 'x'), (b, ''))} < {c}$. The answer is $x < k$. What is $k$?", x0, f"({c} - ({b}))/{a}",
                     [(F(c + b, a), "Move the constant with the opposite operation.")],
                     ["Solve it like an equation.", f"Undo the constant, then divide by ${a}$."],
                     f"${a}x < {c - b}$, so $x < {x0}$.", equation=f"{a}*x + ({b}) - ({c})")
    if level == 2:
        a, b = r.randint(-7, -2), nz(r, -10, 10)
        c = a * x0 + b
        return p.num(s, 2, f"Solve ${poly((a, 'x'), (b, ''))} \\ge {c}$. The answer is $x \\le k$ (the sign flips). What is $k$?", x0, f"({c} - ({b}))/({a})",
                     [(-x0, f"Divide by ${a}$: the sign of the result changes too.")],
                     ["Undo the constant first.", f"Divide by ${a}$ and flip the inequality sign."],
                     f"${a}x \\ge {c - b}$; dividing by ${a}$ flips it: $x \\le {x0}$.", equation=f"{a}*x + ({b}) - ({c})")
    if level == 3:
        a, b = r.randint(2, 6), nz(r, -9, 9)
        c = a * x0 + b
        last = x0 - 1
        return p.num(s, 3, f"What is the largest integer that satisfies ${poly((a, 'x'), (b, ''))} < {c}$?", last, f"ceiling(Rational({c} - ({b}), {a})) - 1",
                     [(x0, "The inequality is strict, so the boundary itself doesn't work.")],
                     [f"Solve: $x < {x0}$.", "Which integers are less than that?"],
                     f"$x < {x0}$, so the largest integer is ${last}$.")
    budget, fee, each = r.randint(40, 120), r.randint(5, 20), r.randint(3, 9)
    v = (budget - fee) // each
    return p.num(s, 4, f"You have ${budget}$ dollars. Entry costs ${fee}$ dollars and each ride costs ${each}$. What is the most rides you can take?",
                 v, f"floor(Rational({budget} - {fee}, {each}))",
                 [(budget // each, f"Pay the ${fee}$ entry first."), (v + 1, "That many rides would go over budget.")],
                 [f"${fee} + {each}x \\le {budget}$.", f"$x \\le \\frac{{{budget - fee}}}{{{each}}}$; round down."],
                 f"$x \\le {ftex(F(budget - fee, each))}$, so at most ${v}$ rides.")


def compound(p, r, level):
    s = "compound-inequalities"
    lo, hi = sorted(r.sample(range(-8, 9), 2))
    if hi - lo < 2:
        return False
    a, b = r.randint(2, 5), nz(r, -6, 6)
    L, H = a * lo + b, a * hi + b
    if level in (1, 2):
        which, v, sym = ("left", lo, "Rational") if level == 1 else ("right", hi, "Rational")
        q = "left end $m$" if level == 1 else "right end $n$"
        return p.num(s, level, f"Solve ${L} < {poly((a, 'x'), (b, ''))} < {H}$. The answer is $m < x < n$. What is the {q}?",
                     v, f"Rational({L if level == 1 else H} - ({b}), {a})",
                     [(F((L if level == 1 else H) + b, a), "Do the same step to all three parts."), (L if level == 1 else H, f"Undo the constant and divide by ${a}$.")],
                     ["Work on all three parts at once.", f"Undo the ${b:+d}$, then divide by ${a}$."],
                     f"${L - b} < {a}x < {H - b}$, so ${lo} < x < {hi}$.", equation=f"{a}*x + ({b}) - ({L if level == 1 else H})")
    if level == 3:
        v = hi - lo + 1
        return p.num(s, 3, f"How many integers satisfy ${L} \\le {poly((a, 'x'), (b, ''))} \\le {H}$?", v, f"({hi}) - ({lo}) + 1",
                     [(v - 1, "Both ends are included ($\\le$).")],
                     ["Solve for $x$ first.", f"${lo} \\le x \\le {hi}$; count from ${lo}$ to ${hi}$."],
                     f"${lo} \\le x \\le {hi}$ holds ${v}$ integers.")
    t1, t2 = r.randint(14, 20), r.randint(24, 30)
    return p.num(s, 4, f"A plant grows best between ${t1}^\\circ$C and ${t2}^\\circ$C, endpoints included. How many whole-degree temperatures is that?",
                 t2 - t1 + 1, f"{t2} - {t1} + 1",
                 [(t2 - t1, "Both endpoints count.")],
                 [f"${t1} \\le t \\le {t2}$.", "Count from the low end to the high end."],
                 f"From ${t1}$ to ${t2}$ inclusive is ${t2 - t1 + 1}$ temperatures.")


# ======================= Unit 5: graphing =======================

def coord_plane(p, r, level):
    s = "coordinate-plane"
    if level == 1:
        x, y = nz(r, -9, 9), nz(r, -9, 9)
        q = 1 if x > 0 and y > 0 else 2 if x < 0 < y else 3 if x < 0 and y < 0 else 4
        return p.num(s, 1, f"Which quadrant is $({x}, {y})$ in? (Type $1$, $2$, $3$ or $4$.)", q, str(q),
                     [(5 - q if q in (1, 4) else 5 - q, "Quadrants count counter-clockwise from the top right.")],
                     ["Quadrant $1$ is top right.", f"Is $x$ {'positive' if x > 0 else 'negative'} and $y$ {'positive' if y > 0 else 'negative'}?"],
                     f"$x {'>' if x > 0 else '<'} 0$ and $y {'>' if y > 0 else '<'} 0$: quadrant ${q}$.")
    if level == 2:
        x, y1, y2 = nz(r, -8, 8), r.randint(-9, 9), r.randint(-9, 9)
        if y1 == y2 or (y1 > 0) == (y2 > 0):
            return False
        return p.num(s, 2, f"How far apart are $({x}, {y1})$ and $({x}, {y2})$?", abs(y1 - y2), f"Abs({y1} - ({y2}))",
                     [(abs(abs(y1) - abs(y2)), "They are on opposite sides of the $x$-axis: add the distances to it.")],
                     ["Only $y$ changes.", f"From ${y1}$ to ${y2}$."],
                     f"$|{y1} - {n(y2)}| = {abs(y1 - y2)}$.")
    if level == 3:
        x, y = nz(r, -9, 9), nz(r, -9, 9)
        axis = r.choice(["x", "y"])
        v = -y if axis == "x" else -x
        coord = "y" if axis == "x" else "x"
        return p.num(s, 3, f"Reflect $({x}, {y})$ over the ${axis}$-axis. What is the new ${coord}$-coordinate?", v, f"-({y if axis == 'x' else x})",
                     [(-v, f"Reflecting over the ${axis}$-axis flips the ${coord}$-coordinate.")],
                     [f"The ${axis}$-axis is a mirror.", f"The ${coord}$ value changes sign."],
                     f"$({x}, {y}) \\to ({x if axis == 'x' else -x}, {-y if axis == 'x' else y})$.")
    x1, x2 = nz(r, -9, 9), nz(r, -9, 9)
    if (x1 + x2) % 2 or x1 == x2:
        return False
    y1, y2 = r.randint(-5, 5), r.randint(-5, 5)
    return p.num(s, 4, f"What is the $x$-coordinate of the midpoint of $({x1}, {y1})$ and $({x2}, {y2})$?", (x1 + x2) // 2, f"({x1} + ({x2}))/2",
                 [(x1 + x2, "Average them: divide the sum by $2$."), (F(x2 - x1, 2), "Add the $x$-values, then halve.")],
                 ["The midpoint is halfway between.", "Average the two $x$-values."],
                 f"$\\frac{{{x1} + {n(x2)}}}{{2}} = {(x1 + x2) // 2}$.")


def graph_points(p, r, level):
    s = "graph-by-points"
    m, b = nz(r, -4, 4), nz(r, -6, 6)
    if level == 1:
        x = r.randint(-4, 5)
        return p.num(s, 1, f"For $y = {poly((m, 'x'), (b, ''))}$, what is $y$ when $x = {x}$?", m * x + b, f"({m})*({x}) + ({b})",
                     [(m * x - b if b else m * x + 1, "Keep the sign of the constant."), (m + x + b, "Multiply the slope by $x$.")],
                     ["Replace $x$.", f"$({m})({x}) = {m * x}$."],
                     f"$y = {m * x} {'+' if b > 0 else '-'} {abs(b)} = {m * x + b}$.")
    if level == 2:
        x = r.randint(-5, 5)
        y = m * x + b
        return p.num(s, 2, f"The point $({x}, k)$ is on $y = {poly((m, 'x'), (b, ''))}$. What is $k$?", y, f"({m})*({x}) + ({b})",
                     [(x, "$k$ is the $y$-value."), (-y, "Recheck the signs.")],
                     ["Every point on the line makes the equation true.", f"Put $x = {x}$ in."],
                     f"$k = {poly((m, 'x'), (b, '')).replace('x', f'({x})')} = {y}$.")
    if level == 3:
        x = nz(r, -6, 6)
        y = m * x + b
        return p.num(s, 3, f"The point $(k, {y})$ is on $y = {poly((m, 'x'), (b, ''))}$. What is $k$?", x, f"({y} - ({b}))/({m})",
                     [(y, "$k$ is the $x$-value: solve for $x$."), (-x, "Watch the signs when dividing.")],
                     [f"Set ${poly((m, 'x'), (b, ''))} = {y}$.", "Solve for $x$."],
                     f"${m}x = {y - b}$, so $x = {x}$.", equation=f"({m})*x + ({b}) - ({y})")
    start, rate, t = r.randint(5, 50), r.randint(2, 12), r.randint(2, 10)
    return p.num(s, 4, f"A savings jar starts with ${start}$ dollars and gains ${rate}$ dollars each week: $y = {rate}x + {start}$. How much is in it after ${t}$ weeks?",
                 start + rate * t, f"{rate}*{t} + {start}",
                 [(rate * t, f"Add the starting ${start}$."), ((start + rate) * t, "Only the weekly amount repeats.")],
                 [f"Replace $x$ with ${t}$.", f"${rate} \\times {t} = {rate * t}$."],
                 f"$y = {rate * t} + {start} = {start + rate * t}$ dollars.")


def intercepts(p, r, level):
    s = "intercepts"
    if level in (1, 2):
        a, b = nzo(r, -6, 6), nzo(r, -6, 6)
        x0, y0 = nz(r, -6, 6), nz(r, -6, 6)
        c = a * x0 * b
        # intercepts: x = c/a, y = c/b
        if level == 1:
            return p.num(s, 1, f"What is the $y$-intercept of ${poly((a, 'x'), (b, 'y'))} = {c}$? (Give the $y$-value.)", F(c, b), f"Rational({c}, {b})",
                         [(F(c, a), "That's the $x$-intercept. Set $x = 0$ for the $y$-intercept."), (F(-c, b), "Divide by the coefficient of $y$, sign included.")],
                         ["On the $y$-axis, $x = 0$.", f"Solve ${b}y = {c}$."],
                         f"${b}y = {c}$, so $y = {ftex(F(c, b))}$.")
        return p.num(s, 2, f"What is the $x$-intercept of ${poly((a, 'x'), (b, 'y'))} = {c}$? (Give the $x$-value.)", F(c, a), f"Rational({c}, {a})",
                     [(F(c, b), "That's the $y$-intercept. Set $y = 0$ for the $x$-intercept."), (F(-c, a), "Divide by the coefficient of $x$, sign included.")],
                     ["On the $x$-axis, $y = 0$.", f"Solve ${a}x = {c}$."],
                     f"${a}x = {c}$, so $x = {ftex(F(c, a))}$.", equation=f"{a}*x - ({c})")
    if level == 3:
        m, x0 = nzo(r, -5, 5), nz(r, -6, 6)
        b = -m * x0
        return p.num(s, 3, f"Where does $y = {poly((m, 'x'), (b, ''))}$ cross the $x$-axis? (Give the $x$-value.)", x0, f"Rational(-({b}), {m})",
                     [(b, "That's the $y$-intercept."), (-x0, "Solve $0 = " + poly((m, 'x'), (b, '')) + "$ carefully.")],
                     ["Set $y = 0$.", f"Solve ${poly((m, 'x'), (b, ''))} = 0$."],
                     f"${m}x = {-b}$, so $x = {x0}$.", equation=f"({m})*x + ({b})")
    full, rate = r.randint(4, 12) * 10, r.choice([2, 4, 5, 10])
    if full % rate:
        return False
    return p.num(s, 4, f"A tank holds ${full}$ litres and drains at ${rate}$ litres per minute: $y = {full} - {rate}x$. What is the $x$-intercept (minutes until empty)?",
                 full // rate, f"Rational({full}, {rate})",
                 [(full, "That's the $y$-intercept, the starting amount."), (full - rate, "Set $y = 0$ and solve.")],
                 ["Empty means $y = 0$.", f"$0 = {full} - {rate}x$."],
                 f"${rate}x = {full}$, so $x = {full // rate}$ minutes.", equation=f"{full} - {rate}*x")


def slope(p, r, level):
    s = "slope"
    if level in (1, 2, 3):
        x1, y1 = r.randint(-6, 6), r.randint(-6, 6)
        dx = nz(r, -6, 6) if level > 1 else r.randint(1, 6)
        dy = nz(r, -9, 9)
        if level == 1 and dy % dx:
            dy = dx * nz(r, -3, 3)
        x2, y2 = x1 + dx, y1 + dy
        m = F(dy, dx)
        if level == 3:
            return p.num(s, 3, f"A line goes through $({x1}, {y1})$ and $({x2}, {y2})$. What is its slope? (A fraction is fine.)", m, f"Rational({y2} - ({y1}), {x2} - ({x1}))",
                         [(F(dx, dy) if dy else 1, "Slope is rise over run: $y$ change on top."), (-m, "Subtract in the same order top and bottom.")],
                         ["$m = \\frac{y_2 - y_1}{x_2 - x_1}$.", f"Rise ${y2} - {n(y1)} = {dy}$, run ${x2} - {n(x1)} = {dx}$."],
                         f"$m = \\frac{{{dy}}}{{{dx}}} = {ftex(m)}$.")
        return p.num(s, level, f"What is the slope of the line through $({x1}, {y1})$ and $({x2}, {y2})$?", m, f"Rational({y2} - ({y1}), {x2} - ({x1}))",
                     [(F(dx, dy) if dy else 1, "Rise over run: put the $y$ change on top."), (-m, "Subtract the coordinates in the same order.")],
                     ["Slope is rise over run.", f"Rise: ${y2} - {n(y1)} = {dy}$."],
                     f"Rise ${dy}$, run ${dx}$: $m = {ftex(m)}$.")
    rise, run = r.randint(1, 4), r.choice([10, 12, 20, 25])
    return p.num(s, 4, f"A ramp rises ${rise}$ m over a horizontal distance of ${run}$ m. What is its slope? (A fraction or decimal is fine.)", F(rise, run), f"Rational({rise}, {run})",
                 [(F(run, rise), "Rise goes on top, run on the bottom.")],
                 ["Slope $= \\frac{\\text{rise}}{\\text{run}}$.", f"$\\frac{{{rise}}}{{{run}}}$."],
                 f"$m = {ftex(F(rise, run))}$.")


def slope_int(p, r, level):
    s = "slope-intercept-form"
    m, b = nz(r, -5, 5), nz(r, -9, 9)
    if level == 1:
        return p.num(s, 1, f"What is the slope of $y = {poly((m, 'x'), (b, ''))}$?", m, str(m),
                     [(b, "That's the $y$-intercept. The slope multiplies $x$.")],
                     ["In $y = mx + b$, $m$ is the slope.", "Look at the number in front of $x$."],
                     f"The slope is ${m}$.")
    if level == 2:
        val = spoly((m, "x"), (b, ""))
        return p.expr(s, 2, f"Write the equation of the line with slope ${m}$ and $y$-intercept ${b}$. Type the right side: $y = \\ldots$", val, f"({m})*x + ({b})",
                      [(spoly((b, "x"), (m, "")), "The slope multiplies $x$; the intercept stands alone.")],
                      ["$y = mx + b$.", f"$m = {m}$, $b = {b}$."],
                      f"$y = {poly((m, 'x'), (b, ''))}$.")
    if level == 3:
        a, c = nzo(r, -6, 6), nz(r, -12, 12)
        bb = r.choice([1, 2, 3])
        # a x + bb*y = c  ->  y = -a/bb x + c/bb
        mm = F(-a, bb)
        return p.num(s, 3, f"Rewrite ${poly((a, 'x'), (bb, 'y'))} = {c}$ in slope-intercept form. What is the slope?", mm, f"Rational(-({a}), {bb})",
                     [(F(a, bb), f"Move ${poly((a, 'x'))}$ to the other side: its sign changes."), (F(c, bb), "That's the intercept.")],
                     ["Get $y$ alone.", f"${bb}y = {poly((-a, 'x'), (c, ''))}$, then divide by ${bb}$." if bb > 1 else f"$y = {poly((-a, 'x'), (c, ''))}$."],
                     f"$y = {ftex(mm)}x + {ftex(F(c, bb))}$, so the slope is ${ftex(mm)}$.".replace("+ -", "- "))
    start, rate = r.randint(10, 60), r.randint(2, 15)
    val = f"{rate}*x + {start}"
    return p.expr(s, 4, f"A phone plan costs ${start}$ dollars plus ${rate}$ dollars per gigabyte. Write the cost $y$ for $x$ gigabytes: $y = \\ldots$", val, val,
                  [(f"{start}*x + {rate}", "The per-gigabyte price is the slope.")],
                  ["The rate per gigabyte is the slope.", "The fixed cost is the intercept."],
                  f"$y = {rate}x + {start}$.")


def point_slope(p, r, level):
    s = "point-slope-form"
    m, x1, y1 = nz(r, -5, 5), nz(r, -6, 6), r.randint(-8, 8)
    b = y1 - m * x1
    if level == 1:
        x2 = x1 + r.randint(1, 4)
        return p.num(s, 1, f"A line has slope ${m}$ and passes through $({x1}, {y1})$. What is $y$ when $x = {x2}$?", y1 + m * (x2 - x1), f"{y1} + ({m})*({x2} - ({x1}))",
                     [(y1 + m * x2, "Use the change in $x$ from the known point."), (y1 - m * (x2 - x1), "Moving right adds slope × run.")],
                     [f"$x$ changes by ${x2 - x1}$.", f"$y$ changes by ${m} \\times {x2 - x1}$."],
                     f"$y = {y1} + ({m})({x2 - x1}) = {y1 + m * (x2 - x1)}$.")
    if level == 2:
        return p.num(s, 2, f"A line has slope ${m}$ and passes through $({x1}, {y1})$. What is its $y$-intercept?", b, f"{y1} - ({m})*({x1})",
                     [(y1 + m * x1, f"Solve ${y1} = {m}({x1}) + b$: subtract."), (y1, "That's the $y$ of the given point, not where it crosses the axis.")],
                     [f"Use $y = mx + b$ with the point.", f"${y1} = ({m})({x1}) + b$."],
                     f"$b = {y1} - {n(m * x1)} = {b}$.", equation=f"{y1} - (({m})*({x1}) + x)")
    if level == 3:
        val = spoly((m, "x"), (b, ""))
        return p.expr(s, 3, f"Write the line with slope ${m}$ through $({x1}, {y1})$ in slope-intercept form: $y = \\ldots$", val, f"({m})*(x - ({x1})) + ({y1})",
                      [(spoly((m, "x"), (y1, "")), "Find $b$ from the point; it isn't the point's $y$."),
                       (spoly((m, "x"), (y1 + m * x1, "")), f"$y - {n(y1)} = {m}(x - {n(x1)})$: distribute carefully.")],
                      [f"$y - {n(y1)} = {m}(x - {n(x1)})$.", "Distribute and solve for $y$."],
                      f"$y = {poly((m, 'x'), (b, ''))}$.")
    xa, ya = r.randint(-5, 0), r.randint(-6, 6)
    xb, yb = xa + r.randint(1, 4), ya + nz(r, -4, 4) * 1
    mm = F(yb - ya, xb - xa)
    if mm.denominator != 1:
        return False
    bb = ya - mm * xa
    val = spoly((int(mm), "x"), (int(bb), ""))
    return p.expr(s, 4, f"Write the line through $({xa}, {ya})$ and $({xb}, {yb})$ in slope-intercept form: $y = \\ldots$", val,
                  f"solve([y - ({ya}) - Rational({yb} - ({ya}), {xb} - ({xa}))*(x - ({xa}))], [y])[y]",
                  [(spoly((int(mm), "x"), (ya, "")), "Find the intercept $b$; it isn't the first point's $y$.")],
                  ["Find the slope first.", f"$m = {ftex(mm)}$; then use a point to find $b$."],
                  f"$m = {ftex(mm)}$ and $b = {ftex(bb)}$: $y = {poly((int(mm), 'x'), (int(bb), ''))}$.")


def par_perp(p, r, level):
    s = "parallel-perpendicular"
    m = F(nz(r, -5, 5), r.choice([1, 1, 2, 3]))
    b = nz(r, -8, 8)
    eq = f"y = {ftex(m)}x {'+' if b > 0 else '-'} {abs(b)}"
    if level == 1:
        return p.num(s, 1, f"What is the slope of a line parallel to ${eq}$?", m, fr(m),
                     [(-1 / m, "That's the perpendicular slope. Parallel lines have equal slopes.")],
                     ["Parallel lines never meet.", "So they rise at the same rate."],
                     f"Same slope: ${ftex(m)}$.")
    if level == 2:
        v = -1 / m
        return p.num(s, 2, f"What is the slope of a line perpendicular to ${eq}$? (A fraction is fine.)", v, f"-1/({fr(m)})" if m.denominator == 1 else f"-1/Rational({m.numerator},{m.denominator})",
                     [(1 / m, "Flip it and change the sign."), (-m, "Flip the fraction as well as changing the sign.")],
                     ["Perpendicular slopes multiply to $-1$.", "Take the negative reciprocal."],
                     f"The negative reciprocal of ${ftex(m)}$ is ${ftex(v)}$.")
    if level == 3:
        mi = nz(r, -4, 4)
        x1, y1 = nz(r, -5, 5), r.randint(-8, 8)
        bb = y1 - mi * x1
        return p.num(s, 3, f"A line is parallel to $y = {poly((mi, 'x'), (b, ''))}$ and passes through $({x1}, {y1})$. What is its $y$-intercept?",
                     bb, f"{y1} - ({mi})*({x1})",
                     [(b, "Parallel lines share a slope, not an intercept."), (y1 + mi * x1, f"Solve ${y1} = {mi}({x1}) + b$ by subtracting.")],
                     [f"Its slope is ${mi}$.", f"${y1} = ({mi})({x1}) + b$."],
                     f"$b = {y1} - {n(mi * x1)} = {bb}$.", equation=f"{y1} - (({mi})*({x1}) + x)")
    a, c = r.randint(1, 4), r.randint(1, 9)
    v = F(-1, a)
    return p.num(s, 4, f"For which slope $k$ is $y = kx$ perpendicular to $y = {poly((a, 'x'), (c, ''))}$? (A fraction is fine.)", v, f"solve(x*{a} + 1, x)",
                 [(F(1, a) if a != 1 else 1, "The product of the slopes must be $-1$."), (-a, "Flip the fraction too.")],
                 [f"$k \\times {a} = -1$.", f"Divide $-1$ by ${a}$."],
                 f"$k = -\\frac{{1}}{{{a}}}$." if a != 1 else "$k = -1$.", equation=f"x*{a} + 1")


# ======================= Unit 6: systems =======================

def _pair(r: random.Random) -> tuple[int, int]:
    return nz(r, -6, 6), nz(r, -6, 6)


def sys_graph(p, r, level):
    s = "systems-by-graphing"
    x0, y0 = _pair(r)
    m1, m2 = nz(r, -3, 3), nz(r, -3, 3)
    if m1 == m2:
        return False
    b1, b2 = y0 - m1 * x0, y0 - m2 * x0
    l1, l2 = poly((m1, "x"), (b1, "")), poly((m2, "x"), (b2, ""))
    chk = f"solve([y - ({m1})*x - ({b1}), y - ({m2})*x - ({b2})], [x, y])"
    if level == 1:
        return p.num(s, 1, f"The lines $y = {l1}$ and $y = {l2}$ cross at one point. What is its $x$-coordinate?", x0, f"{chk}[x]",
                     [(y0, "That's the $y$-coordinate."), (-x0, "Recheck the signs when you solve.")],
                     ["Where they cross, both $y$ values are equal.", f"Solve ${l1} = {l2}$."],
                     f"${l1} = {l2}$ gives $x = {x0}$.", equation=f"({m1})*x + ({b1}) - (({m2})*x + ({b2}))")
    if level == 2:
        return p.num(s, 2, f"The lines $y = {l1}$ and $y = {l2}$ cross at one point. What is its $y$-coordinate?", y0, f"{chk}[y]",
                     [(x0, "That's the $x$-coordinate."), (b1, "That's where the first line crosses the $y$-axis.")],
                     ["First find $x$ where they cross.", "Then put it into either equation."],
                     f"They meet at $x = {x0}$, where $y = {y0}$.")
    if level == 3:
        b3 = b1 + nz(r, -5, 5)
        return p.num(s, 3, f"How many solutions does the system $y = {l1}$, $y = {poly((m1, 'x'), (b3, ''))}$ have?", 0, "0",
                     [(1, "Same slope, different intercepts: the lines are parallel."), (2, "Two straight lines meet at most once unless they're the same line.")],
                     ["Compare the slopes.", "Parallel lines never cross."],
                     "Equal slopes with different intercepts are parallel: no solution.")
    f1, r1 = r.randint(10, 40), r.randint(2, 6)
    r2 = r1 + r.randint(1, 5)
    x = r.randint(2, 10)
    f2 = f1 + (r1 - r2) * x
    if f2 < 0:
        return False
    return p.num(s, 4, f"Graphs of two gym plans, $y = {r1}x + {f1}$ and $y = {r2}x + {f2}$, cross where they cost the same. After how many visits $x$ is that?",
                 x, f"solve([y - {r1}*x - {f1}, y - {r2}*x - {f2}], [x, y])[x]",
                 [(f1 + r1 * x, "That's the cost where they meet. The question asks for $x$.")],
                 ["Set the costs equal.", f"${r1}x + {f1} = {r2}x + {f2}$."],
                 f"${f1 - f2} = {r2 - r1}x$, so $x = {x}$.", equation=f"{r1}*x + {f1} - ({r2}*x + {f2})")


def sys_sub(p, r, level):
    s = "systems-by-substitution"
    x0, y0 = _pair(r)
    a, b = nz(r, -3, 4), r.randint(1, 4)
    k = y0 - a * x0
    c = r.randint(1, 4)
    d = c * x0 + b * y0
    line = poly((a, "x"), (k, ""))
    other = f"{poly((c, 'x'), (b, 'y'))} = {d}"
    chk = f"solve([y - ({a})*x - ({k}), {c}*x + {b}*y - ({d})], [x, y])"
    if c + b * a == 0:
        return False
    if level in (1, 3):
        return p.num(s, level, f"Solve by substitution: $y = {line}$ and ${other}$. What is $x$?", x0, f"{chk}[x]",
                     [(y0, "That's $y$."), (F(d, c), "Substitute the whole expression for $y$, brackets included.")],
                     [f"Replace $y$ with $({line})$.", f"${c}x + {b}({line}) = {d}$."],
                     f"${c + b * a}x {'+' if b * k >= 0 else '-'} {abs(b * k)} = {d}$, so $x = {x0}$.", equation=f"{c}*x + {b}*(({a})*x + ({k})) - ({d})")
    if level == 2:
        return p.num(s, 2, f"Solve by substitution: $y = {line}$ and ${other}$. What is $y$?", y0, f"{chk}[y]",
                     [(x0, "That's $x$. Put it back into $y = " + line + "$."), (k, "That's the intercept, not the solution.")],
                     ["Find $x$ first by substituting.", f"Then $y = {line}$."],
                     f"$x = {x0}$, so $y = {y0}$.")
    t = r.randint(10, 30)
    big = r.randint(t // 2 + 1, t - 1)
    small = t - big
    diff = big - small
    if diff <= 0:
        return False
    return p.num(s, 4, f"Two numbers add to ${t}$. One is ${diff}$ more than the other. What is the smaller number?", small,
                 f"solve([x + y - {t}, y - x - {diff}], [x, y])[x]",
                 [(big, "That's the larger number."), (F(t, 2), f"They aren't equal: one is ${diff}$ more.")],
                 [f"Let the smaller be $x$; the larger is $x + {diff}$.", f"$x + x + {diff} = {t}$."],
                 f"$2x = {t - diff}$, so $x = {small}$.", equation=f"x + x + {diff} - {t}")


def sys_elim(p, r, level):
    s = "systems-by-elimination"
    x0, y0 = _pair(r)
    if level in (1, 2):
        a, b, c = r.randint(1, 5), r.randint(1, 5), r.randint(1, 5)
        if a + c == 0:
            return False
        e1, e2 = a * x0 + b * y0, c * x0 - b * y0
        chk = f"solve([{a}*x + {b}*y - ({e1}), {c}*x - {b}*y - ({e2})], [x, y])"
        sys_tex = f"${poly((a, 'x'), (b, 'y'))} = {e1}$ and ${poly((c, 'x'), (-b, 'y'))} = {e2}$"
        if level == 1:
            return p.num(s, 1, f"Add the equations to eliminate $y$: {sys_tex}. What is $x$?", x0, f"{chk}[x]",
                         [(y0, "That's $y$."), (F(e1 - e2, a - c) if a != c else x0 + 1, "Add the equations; don't subtract.")],
                         ["The $y$ terms are opposites.", f"Adding gives ${a + c}x = {e1 + e2}$."],
                         f"${a + c}x = {e1 + e2}$, so $x = {x0}$.", equation=f"{a + c}*x - ({e1 + e2})")
        return p.num(s, 2, f"Solve by elimination: {sys_tex}. What is $y$?", y0, f"{chk}[y]",
                     [(x0, "That's $x$. Put it back to find $y$."), (-y0, "Recheck the sign when you solve for $y$.")],
                     [f"Add them: $x = {x0}$.", f"Then ${a}({x0}) + {b}y = {e1}$."],
                     f"$x = {x0}$, then ${b}y = {e1 - a * x0}$, so $y = {y0}$.")
    if level == 3:
        a, b, c, d = r.randint(1, 4), r.randint(1, 4), r.randint(1, 4), r.randint(1, 4)
        k = r.randint(2, 3)
        # second equation's x coefficient is k*a so multiplying the first by k eliminates x by subtraction
        a2 = k * a
        if a * d - b * a2 == 0:
            return False
        e1, e2 = a * x0 + b * y0, a2 * x0 + d * y0
        return p.num(s, 3, f"Solve ${poly((a, 'x'), (b, 'y'))} = {e1}$ and ${poly((a2, 'x'), (d, 'y'))} = {e2}$. What is $y$?", y0,
                     f"solve([{a}*x + {b}*y - ({e1}), {a2}*x + {d}*y - ({e2})], [x, y])[y]",
                     [(x0, "That's $x$."), (-y0, "Watch signs when you subtract the equations.")],
                     [f"Multiply the first equation by ${k}$.", "Subtract to remove $x$."],
                     f"${k}\\times$ first: ${poly((a2, 'x'), (k * b, 'y'))} = {k * e1}$. Subtracting: ${d - k * b}y = {e2 - k * e1}$, so $y = {y0}$.")
    a, c = r.randint(3, 9), r.randint(3, 9)
    return p.num(s, 4, f"At a fair, $2$ apples and $1$ pear cost ${2 * a + c}$ tokens, and $1$ apple and $1$ pear cost ${a + c}$ tokens. How many tokens is one apple?",
                 a, f"solve([2*x + y - {2 * a + c}, x + y - {a + c}], [x, y])[x]",
                 [(c, "That's the pear."), (2 * a + c - (a + c) + c, "Subtract the equations: the pear cancels.")],
                 ["Subtract the second equation from the first.", "The pear cancels out."],
                 f"$(2x + y) - (x + y) = {2 * a + c} - {a + c}$, so $x = {a}$.", equation=f"x - ({2 * a + c} - ({a + c}))")


def sys_apps(p, r, level):
    s = "systems-applications"
    if level == 1:
        t, d = r.randint(12, 40), r.randint(2, 10)
        if (t - d) % 2:
            t += 1
        small = (t - d) // 2
        return p.num(s, 1, f"Two numbers have a sum of ${t}$ and a difference of ${d}$. What is the larger number?", small + d,
                     f"solve([x + y - {t}, x - y - {d}], [x, y])[x]",
                     [(small, "That's the smaller number."), (F(t, 2), "They differ, so neither is half the sum.")],
                     ["$x + y = " + str(t) + "$ and $x - y = " + str(d) + "$.", "Add the equations."],
                     f"$2x = {t + d}$, so $x = {small + d}$.", equation=f"2*x - ({t + d})")
    if level == 2:
        pa, pc = r.choice([(12, 7), (10, 6), (15, 8), (9, 5)])
        A, C = r.randint(3, 15), r.randint(3, 15)
        tot, money = A + C, pa * A + pc * C
        return p.num(s, 2, f"Adult tickets cost ${pa}$ dollars and child tickets ${pc}$. ${tot}$ tickets sold for ${money}$ dollars. How many adult tickets?", A,
                     f"solve([x + y - {tot}, {pa}*x + {pc}*y - {money}], [x, y])[x]",
                     [(C, "That's the child tickets."), (F(money, pa), "Not every ticket is an adult ticket.")],
                     [f"$a + c = {tot}$ and ${pa}a + {pc}c = {money}$.", f"Substitute $c = {tot} - a$."],
                     f"${pa}a + {pc}({tot} - a) = {money}$ gives $a = {A}$.", equation=f"{pa}*x + {pc}*({tot} - x) - {money}")
    if level == 3:
        q, dm = r.randint(2, 12), r.randint(2, 12)
        tot, cents = q + dm, 25 * q + 10 * dm
        return p.num(s, 3, f"A jar has ${tot}$ coins, all quarters ($25$¢) and dimes ($10$¢), worth ${cents}$¢. How many quarters?", q,
                     f"solve([x + y - {tot}, 25*x + 10*y - {cents}], [x, y])[x]",
                     [(dm, "That's the dimes."), (F(cents, 25), "Not all the coins are quarters.")],
                     [f"$q + d = {tot}$ and $25q + 10d = {cents}$.", f"Substitute $d = {tot} - q$."],
                     f"$25q + 10({tot} - q) = {cents}$ gives $15q = {cents - 10 * tot}$, so $q = {q}$.", equation=f"25*x + 10*({tot} - x) - {cents}")
    still, cur = r.randint(8, 20), r.randint(1, 5)
    if still <= cur:
        return False
    t = r.choice([2, 3, 4])
    down, up = (still + cur) * t, (still - cur) * t
    return p.num(s, 4, f"A boat goes ${down}$ km downstream in ${t}$ hours and ${up}$ km back upstream in ${t}$ hours. What is its speed in still water, in km/h?",
                 still, f"solve([{t}*(x + y) - {down}, {t}*(x - y) - {up}], [x, y])[x]",
                 [(cur, "That's the current."), (F(down, t), "Downstream speed includes the current.")],
                 [f"Downstream: $b + c = {down // t}$. Upstream: $b - c = {up // t}$.", "Add the two equations."],
                 f"$2b = {down // t + up // t}$, so $b = {still}$ km/h.", equation=f"2*x - ({down // t + up // t})")


GENERATORS_MORE = [
    var_expr, evaluate, combine, distribute, simplify_expr,
    one_add, one_mul, two_step, multi_step, both_sides, literal,
    ineq_notation, solve_ineq, compound,
    coord_plane, graph_points, intercepts, slope, slope_int, point_slope, par_perp,
    sys_graph, sys_sub, sys_elim, sys_apps,
]
