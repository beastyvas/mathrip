"""Original review problems for skills that have a lesson, generated from templates at four
difficulty levels. Every answer is computed here and then re-checked by SymPy in verify.py.

    python pipeline/pools_src.py
    python pipeline/verify.py --problems

Writes content/problems/review.json. The seed is fixed so the pool is stable between runs.
"""
from __future__ import annotations

import math
import random
import re
import sys

import sympy
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from authoring import Lesson  # noqa: E402
from common import PROBLEMS, write_json  # noqa: E402
from pools_a2 import GENERATORS_A2  # noqa: E402
from pools_fq import GENERATORS_FQ  # noqa: E402
from pools_more import GENERATORS_MORE  # noqa: E402

PER_LEVEL = 4
LEVELS = (1, 2, 3, 4)


def n(v: int) -> str:
    """An integer as it appears after an operator: negatives get parentheses."""
    return f"({v})" if v < 0 else str(v)


def frac(v: F) -> str:
    if v.denominator == 1:
        return str(v.numerator)
    sign = "-" if v < 0 else ""
    return f"{sign}\\frac{{{abs(v.numerator)}}}{{{v.denominator}}}"


def ftext(v: F) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def dec(v: F) -> str:
    """Terminating decimal text for a Fraction."""
    s = f"{float(v):.6f}".rstrip("0").rstrip(".")
    assert F(s) == v, (v, s)
    return s


def nz(r: random.Random, lo: int, hi: int) -> int:
    while True:
        v = r.randint(lo, hi)
        if v:
            return v


ONE_COEF = re.compile(r"(?<![\d.\\a-z])1([xy])\b")
ZERO_TERM = re.compile(r" [+-] 0(?=\s*(?:[=$,]|\.(?:\s|$)))")


def tidy(text: str) -> str:
    """Generated math text: 1x -> x and drop "+ 0" terms."""
    return ZERO_TERM.sub("", ONE_COEF.sub(r"\1", text))


def tidy_step(step: dict) -> dict:
    step["prompt"] = tidy(step["prompt"])
    step["explanation"] = tidy(step["explanation"])
    step["hints"] = [tidy(h) for h in step["hints"]]
    for w in step.get("commonWrongAnswers") or []:
        w["feedback"] = tidy(w["feedback"])
    return step


class Pool:
    def __init__(self) -> None:
        self.items: list[tuple[str, int, dict]] = []
        self.seen: set[tuple[str, str]] = set()

    def add(self, skill: str, level: int, prompt: str, value, sympy: str, wrong, hints, explanation) -> bool:
        if (skill, prompt) in self.seen:
            return False
        self.seen.add((skill, prompt))
        value = str(value)
        wrong = [(str(w), fb) for w, fb in wrong if str(w) != value and F(str(w)) != F(value)]
        dedup = {w: fb for w, fb in wrong}
        L = Lesson(skill, "review", "review")
        L.num(prompt, value, sympy, list(dedup.items()), hints, explanation)
        self.items.append((skill, level, tidy_step(L.steps[0])))
        return True

    def num(self, skill, level, prompt, value, sympy, wrong, hints, explanation, equation=None, plot=None) -> bool:
        """Numeric item; value may be a Fraction. equation: an expression in x equal to 0 at the answer."""
        if (skill, prompt) in self.seen:
            return False
        self.seen.add((skill, prompt))
        value = ftext(F(value))
        dedup = {}
        for w, fb in wrong:
            w = ftext(F(w))
            if F(w) != F(value):
                dedup.setdefault(w, fb)
        L = Lesson(skill, "review", "review")
        L.num(prompt, value, sympy, list(dedup.items()), hints, explanation, equation=equation, plot=plot)
        self.items.append((skill, level, tidy_step(L.steps[0])))
        return True

    def expr(self, skill, level, prompt, value, sympy_src, wrong, hints, explanation, form=None, plot=None) -> bool:
        """Algebraic item in SymPy syntax (variables x and y, which the keypad has)."""
        if (skill, prompt) in self.seen:
            return False
        self.seen.add((skill, prompt))
        key = sympy.sympify(value)
        if form not in ("factored", "positive", "vertex"):  # SymPy would rewrite 3*(x + 2) as 3*x + 6
            value = str(key)  # tidy "(12)*x + (6)" -> "12*x + 6"
        dedup = {}
        for w, fb in wrong:
            wv = sympy.sympify(w)
            if sympy.simplify(wv - key) != 0:
                dedup.setdefault(str(wv), fb)
        L = Lesson(skill, "review", "review")
        L.expr(prompt, value, sympy_src, list(dedup.items()), hints, explanation, form=form, plot=plot)
        self.items.append((skill, level, tidy_step(L.steps[0])))
        return True


# ---------- integers-add-subtract ----------

def int_add(p: Pool, r: random.Random, level: int) -> bool:
    s = "integers-add-subtract"
    if level == 1:
        a, b = nz(r, -9, 9), nz(r, -9, 9)
        if a > 0 and b > 0:
            a = -a
        v = a + b
        return p.add(s, 1, f"Compute ${a} + {n(b)}$.", v, f"{a} + ({b})",
                     [(-v, "Check the sign: which number is farther from $0$?")],
                     [f"Start at ${a}$ on the number line and move {abs(b)} steps {'right' if b > 0 else 'left'}."],
                     f"From ${a}$, moving {abs(b)} {'right' if b > 0 else 'left'} lands on ${v}$.")
    if level == 2:
        a, b = nz(r, -12, 12), r.randint(-12, -1)
        v = a - b
        return p.add(s, 2, f"Compute ${a} - {n(b)}$.", v, f"{a} - ({b})",
                     [(a + b, "Subtracting a negative means adding its opposite.")],
                     ["Rewrite subtraction as adding the opposite.", f"${a} - {n(b)} = {a} + {-b}$"],
                     f"${a} - {n(b)} = {a} + {-b} = {v}$.")
    if level == 3:
        a, b, c = nz(r, -20, 20), nz(r, -20, 20), nz(r, -20, 20)
        v = a + b - c
        return p.add(s, 3, f"Compute ${a} + {n(b)} - {n(c)}$.", v, f"{a} + ({b}) - ({c})",
                     [(a + b + c, f"Subtracting ${n(c)}$ is adding ${-c}$."), (a - b - c, "Add the middle number, don't subtract it.")],
                     ["Work left to right.", f"First ${a} + {n(b)} = {a + b}$."],
                     f"${a} + {n(b)} = {a + b}$, then ${a + b} - {n(c)} = {v}$.")
    t, drop, rise = r.randint(-8, 6), r.randint(7, 15), r.randint(3, 12)
    v = t - drop + rise
    return p.add(s, 4, f"At dawn it is ${t}^\\circ$C. By noon the temperature drops ${drop}$ degrees, then it rises ${rise}$ degrees by evening. What is the evening temperature in $^\\circ$C?",
                 v, f"{t} - {drop} + {rise}",
                 [(t + drop - rise, "A drop subtracts and a rise adds."), (t - drop - rise, "The rise goes up.")],
                 ["Write it as one expression: start, minus the drop, plus the rise.", f"${t} - {drop} = {t - drop}$"],
                 f"${t} - {drop} = {t - drop}$, then ${t - drop} + {rise} = {v}$.")


# ---------- integers-multiply-divide ----------

def int_mul(p: Pool, r: random.Random, level: int) -> bool:
    s = "integers-multiply-divide"
    if level == 1:
        a, b = nz(r, -9, 9), nz(r, -9, 9)
        if (a > 0) == (b > 0):
            b = -b
        v = a * b
        return p.add(s, 1, f"Compute ${a} \\times {n(b)}$.", v, f"({a})*({b})",
                     [(-v, "One negative factor makes the product negative.")],
                     ["Multiply the sizes, then decide the sign.", "Different signs give a negative product."],
                     f"${abs(a)} \\times {abs(b)} = {abs(v)}$, and one negative factor makes it ${v}$.")
    if level == 2:
        b, q = nz(r, -9, 9), nz(r, -9, 9)
        if b > 0 and q > 0:
            b = -b
            q = -q if r.random() < 0.5 else q
        a = b * q
        return p.add(s, 2, f"Compute ${a} \\div {n(b)}$.", q, f"({a})/({b})",
                     [(-q, "Same signs give a positive quotient; different signs give a negative.")],
                     ["Divide the sizes first.", "Then: same signs positive, different signs negative."],
                     f"${abs(a)} \\div {abs(b)} = {abs(q)}$; the signs make it ${q}$.")
    if level == 3:
        a, b, c = nz(r, -6, 6), nz(r, -6, 6), nz(r, -5, 5)
        v = a * b * c
        negs = sum(x < 0 for x in (a, b, c))
        return p.add(s, 3, f"Compute ${n(a)} \\times {n(b)} \\times {n(c)}$.", v, f"({a})*({b})*({c})",
                     [(-v, f"Count the negative factors: there {'is' if negs == 1 else 'are'} {negs}.")],
                     ["Multiply two at a time.", "An even number of negatives gives a positive result."],
                     f"${n(a)} \\times {n(b)} = {a * b}$, then ${a * b} \\times {n(c)} = {v}$.")
    a, b = nz(r, -9, 9), nz(r, -6, 6)
    c = r.choice([d for d in range(-9, 10) if d and (a * b) % d == 0])
    v = F(a * b, c)
    return p.add(s, 4, f"Compute ${n(a)} \\times {n(b)} \\div {n(c)}$.", ftext(v), f"({a})*({b})/({c})",
                 [(ftext(-v), "Track every negative sign, one operation at a time.")],
                 ["Work left to right: multiply first, then divide.", f"${n(a)} \\times {n(b)} = {a * b}$"],
                 f"${n(a)} \\times {n(b)} = {a * b}$, then ${a * b} \\div {n(c)} = {ftext(v)}$.")


# ---------- order-of-operations ----------

def ooo(p: Pool, r: random.Random, level: int) -> bool:
    s = "order-of-operations"
    if level == 1:
        a, b, c = r.randint(2, 15), r.randint(2, 9), r.randint(2, 9)
        v = a + b * c
        return p.add(s, 1, f"Compute ${a} + {b} \\times {c}$.", v, f"{a} + {b}*{c}",
                     [((a + b) * c, "Multiply before adding.")],
                     ["Which comes first, $+$ or $\\times$?", f"${b} \\times {c} = {b * c}$"],
                     f"Multiply first: ${b} \\times {c} = {b * c}$. Then ${a} + {b * c} = {v}$.")
    if level == 2:
        a, b, c, d = r.randint(2, 9), r.randint(2, 9), r.randint(2, 6), r.randint(1, 20)
        v = (a + b) * c - d
        return p.add(s, 2, f"Compute $({a} + {b}) \\times {c} - {d}$.", v, f"({a} + {b})*{c} - {d}",
                     [((a + b) * (c - d), "Subtract last; it isn't inside the parentheses."), (a + b * c - d, "Do the parentheses first.")],
                     ["Parentheses first.", f"${a} + {b} = {a + b}$"],
                     f"${a} + {b} = {a + b}$, then ${a + b} \\times {c} = {(a + b) * c}$, then minus ${d}$ gives ${v}$.")
    if level == 3:
        b, c = r.randint(2, 6), r.choice([2, 3, 4])
        while (b * b) % c:
            b = r.randint(2, 6)
        a = r.randint(b * b // c, 40)
        v = a - b * b // c
        return p.add(s, 3, f"Compute ${a} - {b}^2 \\div {c}$.", v, f"{a} - {b}**2/{c}",
                     [(a - b * 2 // c if (b * 2) % c == 0 else a - b * b, f"${b}^2$ means ${b} \\times {b}$, not ${b} \\times 2$."),
                      (ftext(F(a - b * b, c)), "Divide before subtracting.")],
                     ["Exponent first, then divide, then subtract.", f"${b}^2 = {b * b}$"],
                     f"${b}^2 = {b * b}$, ${b * b} \\div {c} = {b * b // c}$, and ${a} - {b * b // c} = {v}$.")
    a, b, c, d = r.randint(2, 20), r.randint(1, 9), r.randint(1, 9), r.randint(2, 4)
    if b == c:
        c = b + 1
    v = a - (b - c) ** 2 * d
    inner = b - c
    return p.add(s, 4, f"Compute ${a} - ({b} - {c})^2 \\times {d}$.", v, f"{a} - ({b} - {c})**2*{d}",
                 [((a - inner ** 2) * d, "Multiply before subtracting."), (a - (inner * d) ** 2, "Square the group before multiplying.")],
                 ["Parentheses, then the exponent, then multiply, then subtract.", f"${b} - {c} = {inner}$"],
                 f"${b} - {c} = {inner}$, ${n(inner)}^2 = {inner ** 2}$, ${inner ** 2} \\times {d} = {inner ** 2 * d}$, and ${a} - {inner ** 2 * d} = {v}$.")


# ---------- fractions-operations ----------

def fr(r: random.Random, dens=(2, 3, 4, 5, 6, 8, 10, 12)) -> F:
    d = r.choice(dens)
    return F(r.randint(1, d - 1), d)


HINT = "(Type a fraction like 5/6.)"


def fractions(p: Pool, r: random.Random, level: int) -> bool:
    s = "fractions-operations"
    if level == 1:
        d = r.choice([5, 7, 8, 9, 11, 12])
        a, b = r.randint(1, d - 2), r.randint(1, d - 2)
        x, y = F(a, d), F(b, d)
        v = x + y
        return p.add(s, 1, f"Compute $\\frac{{{a}}}{{{d}}} + \\frac{{{b}}}{{{d}}}$. {HINT}",
                     ftext(v), f"Rational({a},{d}) + Rational({b},{d})",
                     [(f"{a + b}/{2 * d}", "Same denominator: keep it, add the tops.")],
                     ["The pieces are the same size, so count them.", f"${a} + {b} = {a + b}$ pieces of size $\\frac{{1}}{{{d}}}$."],
                     f"$\\frac{{{a}}}{{{d}}} + \\frac{{{b}}}{{{d}}} = \\frac{{{a + b}}}{{{d}}}$" + (f" $= {frac(v)}$." if v.denominator != d else "."))
    if level == 2:
        x, y = fr(r), fr(r)
        if x.denominator == y.denominator:
            return False
        op = r.choice(["+", "-"])
        v = x + y if op == "+" else x - y
        lcd = math.lcm(x.denominator, y.denominator)
        bad = F(x.numerator + y.numerator if op == "+" else x.numerator - y.numerator, x.denominator + y.denominator)
        return p.add(s, 2, f"Compute ${frac(x)} {op} {frac(y)}$. {HINT}", ftext(v),
                     f"Rational({x.numerator},{x.denominator}) {op} Rational({y.numerator},{y.denominator})",
                     [(ftext(bad), "Denominators can't be added or subtracted straight across.")],
                     [f"Rewrite both over a common denominator, like ${lcd}$.",
                      f"${frac(x)} = \\frac{{{x.numerator * lcd // x.denominator}}}{{{lcd}}}$ and ${frac(y)} = \\frac{{{y.numerator * lcd // y.denominator}}}{{{lcd}}}$."],
                     f"Over ${lcd}$: $\\frac{{{x.numerator * lcd // x.denominator}}}{{{lcd}}} {op} \\frac{{{y.numerator * lcd // y.denominator}}}{{{lcd}}} = {frac(v)}$.")
    if level == 3:
        x, y = fr(r), fr(r)
        v = x * y
        return p.add(s, 3, f"Compute ${frac(x)} \\times {frac(y)}$. {HINT}", ftext(v),
                     f"Rational({x.numerator},{x.denominator})*Rational({y.numerator},{y.denominator})",
                     [(ftext(x / y), "That's dividing. To multiply, go tops times tops, bottoms times bottoms.")],
                     ["Multiply the tops together and the bottoms together.", "Simplify at the end."],
                     f"$\\frac{{{x.numerator} \\times {y.numerator}}}{{{x.denominator} \\times {y.denominator}}} = {frac(v)}$.")
    x, y = fr(r), fr(r)
    if x == y:
        return False
    v = x / y
    return p.add(s, 4, f"Compute ${frac(x)} \\div {frac(y)}$. {HINT}", ftext(v),
                 f"Rational({x.numerator},{x.denominator})/Rational({y.numerator},{y.denominator})",
                 [(ftext(x * y), "That's multiplying. Flip the second fraction first."), (ftext(y / x), "Flip the second fraction, not the first.")],
                 ["Dividing by a fraction is multiplying by its reciprocal.", f"${frac(x)} \\times \\frac{{{y.denominator}}}{{{y.numerator}}}$"],
                 f"${frac(x)} \\div {frac(y)} = {frac(x)} \\times \\frac{{{y.denominator}}}{{{y.numerator}}} = {frac(v)}$.")


# ---------- decimals-percents ----------

def decimals(p: Pool, r: random.Random, level: int) -> bool:
    s = "decimals-percents"
    if level == 1:
        x, y = F(r.randint(11, 99), 10), F(r.randint(1, 99), 100)
        v = x + y
        return p.add(s, 1, f"Compute ${dec(x)} + {dec(y)}$.", dec(v), f"Rational({x.numerator},{x.denominator}) + Rational({y.numerator},{y.denominator})",
                     [(dec(F(x.numerator + y.numerator, 100)), "Line up the decimal points before adding.")],
                     ["Line up the decimal points.", f"Write ${dec(x)}$ as ${float(x):.2f}$."],
                     f"${float(x):.2f} + {float(y):.2f} = {dec(v)}$.")
    if level == 2:
        pct, base = r.choice([5, 10, 20, 25, 30, 40, 75]), r.choice([20, 40, 60, 80, 120, 200, 360])
        v = F(pct, 100) * base
        return p.add(s, 2, f"What is ${pct}\\%$ of ${base}$?", dec(v), f"Rational({pct},100)*{base}",
                     [(pct * base, "Percent means out of $100$: divide by $100$.")],
                     [f"${pct}\\% = {dec(F(pct, 100))}$.", f"Multiply ${dec(F(pct, 100))} \\times {base}$."],
                     f"${pct}\\%$ of ${base}$ is ${dec(F(pct, 100))} \\times {base} = {dec(v)}$.")
    if level == 3:
        num, den = r.choice([(1, 4), (3, 4), (1, 5), (2, 5), (3, 8), (5, 8), (7, 20), (9, 25), (1, 8)])
        v = F(num, den) * 100
        return p.add(s, 3, f"Write $\\frac{{{num}}}{{{den}}}$ as a percent. (Type just the number, like 12.5)",
                     dec(v), f"Rational({num},{den})*100",
                     [(dec(F(num, den)), "That's the decimal. Multiply by $100$ for a percent.")],
                     [f"First divide: ${num} \\div {den}$.", "Then multiply by $100$."],
                     f"$\\frac{{{num}}}{{{den}}} = {dec(F(num, den))}$, and ${dec(F(num, den))} \\times 100 = {dec(v)}$, so ${dec(v)}\\%$.")
    price, pct = r.choice([40, 60, 80, 120, 150, 250]), r.choice([10, 15, 20, 25, 30, 35])
    v = price * (1 - F(pct, 100))
    return p.add(s, 4, f"A jacket costs ${price}$ dollars and is ${pct}\\%$ off. What is the sale price in dollars?",
                 dec(v), f"{price}*(1 - Rational({pct},100))",
                 [(dec(price * F(pct, 100)), "That's the discount. Subtract it from the price."), (price - pct, "The discount is a percent of the price, not dollars.")],
                 [f"Find ${pct}\\%$ of ${price}$.", "Subtract that from the price."],
                 f"${pct}\\%$ of ${price}$ is ${dec(price * F(pct, 100))}$, so the price is ${price} - {dec(price * F(pct, 100))} = {dec(v)}$.")


GENERATORS = [int_add, int_mul, ooo, fractions, decimals, *GENERATORS_MORE, *GENERATORS_A2, *GENERATORS_FQ]


def build() -> list[dict]:
    rng = random.Random(20261218)
    pool = Pool()
    for gen in GENERATORS:
        for level in LEVELS:
            made, tries = 0, 0
            while made < PER_LEVEL:
                tries += 1
                if tries > 500:
                    raise RuntimeError(f"{gen.__name__} level {level}: could not make {PER_LEVEL} distinct items")
                made += gen(pool, rng, level)
    problems = []
    counters: dict[str, int] = {}
    for skill, level, step in pool.items:
        counters[skill] = counters.get(skill, 0) + 1
        step["id"] = f"rv-{skill}-{counters[skill]:02d}"
        step["feedback"] = {"correct": "", "incorrect": ""}
        problems.append({"id": step["id"], "skillId": skill, "difficulty": level, "step": step})
    return problems


if __name__ == "__main__":
    problems = build()
    write_json(PROBLEMS / "review.json", {"pool": "review", "problems": problems})
    print(f"wrote {len(problems)} review problems")
