"""Hand-written placement items: one original problem per skill, mostly typed answers so
guessing is rare. Writes content/problems/placement.json, then verify it with:

    python pipeline/placement_src.py
    python pipeline/verify.py --problems
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from authoring import Lesson  # noqa: E402
from common import CONTENT, PROBLEMS, load_skills, write_json  # noqa: E402

ITEMS: list[tuple[str, int, object]] = []


def item(skill: str, difficulty: int):
    """Decorator-free helper: returns a Lesson whose single step becomes the item."""
    L = Lesson(skill, "placement", "placement")
    ITEMS.append((skill, difficulty, L))
    return L


def build() -> list[dict]:
    # --- Unit 1: numbers ---
    item("integers-add-subtract", 1).num(
        "Compute $-7 + 12 - (-3)$.", 8, "-7 + 12 - (-3)",
        [(2, "Subtracting $-3$ adds $3$."), (-22, "Start at $-7$ and move $12$ to the right.")], [], "")
    item("integers-multiply-divide", 1).num(
        "Compute $(-6) \\times 4 \\div (-3)$.", 8, "(-6)*4/(-3)",
        [(-8, "Two negative signs make a positive.")], [], "")
    item("order-of-operations", 2).num(
        "Compute $18 - 3 \\times (4 - 1)^2$.", -9, "18 - 3*(4 - 1)**2",
        [(135, "Multiply before subtracting."), (9, "Square the $3$ inside the group before multiplying.")], [], "")
    item("fractions-operations", 2).num(
        "Compute $\\frac{2}{3} + \\frac{3}{4}$. Enter a fraction.", "17/12", "Rational(2,3) + Rational(3,4)",
        [("5/7", "Tops and bottoms can't be added straight across.")], [], "")
    item("decimals-percents", 2).num(
        "What is $15\\%$ of $80$?", 12, "Rational(15,100)*80",
        [(1200, "Percent means out of $100$.")], [], "")
    # --- Unit 2: expressions ---
    item("variables-expressions", 2).mc(
        "Which expression means \"five less than twice a number $n$\"?",
        [("$2n - 5$", ""), ("$5 - 2n$", "That is twice $n$ less than five."),
         ("$2(n - 5)$", "That doubles five less than $n$."), ("$2n + 5$", "Less than means subtract.")],
        0, [], "", sympy="2*n - 5")
    item("evaluate-expressions", 2).num(
        "Evaluate $3x^2 - 2x$ when $x = -2$.", 16, "3*(-2)**2 - 2*(-2)",
        [(8, "$-2x$ with $x = -2$ is $+4$."), (40, "Only $x$ is squared, not $3x$.")], [], "")
    item("combine-like-terms", 2).expr(
        "Simplify $4x + 7 - x + 2$.", "3*x + 9", "4*x + 7 - x + 2",
        [("4*x + 9", "$-x$ is $-1x$; combine it with $4x$."), ("5*x + 9", "Subtract $x$, don't add it.")],
        [], "", form="simplified")
    item("distributive-property", 3).expr(
        "Expand $-3(2x - 5)$.", "-6*x + 15", "expand(-3*(2*x - 5))",
        [("-6*x - 15", "A negative times a negative is positive."), ("-6*x - 5", "Multiply both terms by $-3$.")],
        [], "", form="expanded")
    item("simplify-expressions", 3).expr(
        "Simplify $2(x + 4) - 3(x - 1)$.", "-x + 11", "expand(2*(x + 4) - 3*(x - 1))",
        [("-x + 5", "$-3 \\times -1 = +3$."), ("5*x + 11", "$2x - 3x$ is $-x$.")],
        [], "", form="simplified")
    # --- Unit 3: equations ---
    item("one-step-add-subtract", 2).num(
        "Solve $x - 9 = -4$.", 5, "solve(Eq(x - 9, -4), x)",
        [(-13, "Undo subtracting $9$ by adding $9$.")], [], "", equation="Eq(x - 9, -4)")
    item("one-step-multiply-divide", 2).num(
        "Solve $-4x = 28$.", -7, "solve(Eq(-4*x, 28), x)",
        [(7, "Divide by $-4$, sign included.")], [], "", equation="Eq(-4*x, 28)")
    item("two-step-equations", 3).num(
        "Solve $3x + 5 = -10$.", -5, "solve(Eq(3*x + 5, -10), x)",
        [("-5/3", "Subtract $5$ from both sides first: $3x = -15$.")], [], "", equation="Eq(3*x + 5, -10)")
    item("multi-step-equations", 3).num(
        "Solve $2(x - 3) + 4 = 12$.", 7, "solve(Eq(2*(x - 3) + 4, 12), x)",
        [("11/2", "Distribute the $2$ to both terms: $2x - 6$.")], [], "", equation="Eq(2*(x - 3) + 4, 12)")
    item("variables-both-sides", 3).num(
        "Solve $5x - 7 = 2x + 11$.", 6, "solve(Eq(5*x - 7, 2*x + 11), x)",
        [("4/3", "Add $7$ to both sides: $3x = 18$.")], [], "", equation="Eq(5*x - 7, 2*x + 11)")
    item("literal-equations", 4).expr(
        "Solve $3x + 2y = 12$ for $y$.", "(12 - 3*x)/2", "solve(Eq(3*x + 2*y, 12), y)",
        [("12 - 3*x", "Divide both terms by $2$."), ("(12 + 3*x)/2", "Subtract $3x$ from both sides.")],
        [], "")
    # --- Unit 4: inequalities ---
    item("inequality-notation", 2).mc(
        "Which inequality says \"$x$ is at least $-2$\"?",
        [("$x \\ge -2$", ""), ("$x > -2$", "At least includes $-2$ itself."),
         ("$x \\le -2$", "At least means $-2$ or more."), ("$x < -2$", "That is less than $-2$.")],
        0, [], "")
    item("solve-linear-inequalities", 3).mc(
        "Solve $-2x + 3 > 11$.",
        [("$x < -4$", ""), ("$x > -4$", "Dividing by a negative flips the sign."),
         ("$x < 4$", "Check the sign: $-2x > 8$."), ("$x > -7$", "Subtract $3$ before dividing.")],
        0, [], "")
    item("compound-inequalities", 4).mc(
        "Solve $-1 \\le 2x + 3 < 9$.",
        [("$-2 \\le x < 3$", ""), ("$-2 < x \\le 3$", "Keep each end's sign as written."),
         ("$-4 \\le x < 6$", "Divide every part by $2$ too."), ("$1 \\le x < 6$", "Subtract $3$ from every part.")],
        0, [], "")
    # --- Unit 5: graphing ---
    item("coordinate-plane", 1).mc(
        "In which quadrant is the point $(-3, 5)$?",
        [("I", "Quadrant I has both coordinates positive."), ("II", ""),
         ("III", "Quadrant III has both coordinates negative."), ("IV", "Quadrant IV has $x$ positive, $y$ negative.")],
        1, [], "")
    item("graph-by-points", 3).num(
        "The point $(4, k)$ is on the line $y = -2x + 3$. Find $k$.", -5, "-2*4 + 3",
        [(11, "The slope is $-2$, not $2$.")], [], "")
    item("intercepts", 3).num(
        "What is the $x$-intercept of $3x - 4y = 12$? Enter the $x$-value.", 4, "solve(Eq(3*x, 12), x)",
        [(-3, "That is the $y$-intercept. Set $y = 0$ instead.")], [], "", equation="Eq(3*x, 12)")
    item("slope", 3).num(
        "Find the slope of the line through $(1, -2)$ and $(5, 6)$.", 2, "(6 - (-2))/(5 - 1)",
        [("1/2", "Slope is rise over run."), (-2, "Both points rise from left to right.")], [], "")
    item("slope-intercept-form", 4).expr(
        "Write $2x + 3y = 6$ in slope-intercept form: $y = \\ ?$", "-2*x/3 + 2", "solve(Eq(2*x + 3*y, 6), y)",
        [("2*x/3 + 2", "Subtract $2x$ from both sides first."), ("-2*x + 6", "Divide every term by $3$.")],
        [], "")
    item("point-slope-form", 4).expr(
        "A line has slope $3$ and passes through $(2, -1)$. Write it as $y = \\ ?$", "3*x - 7",
        "expand(3*(x - 2) - 1)",
        [("3*x - 5", "Start from $y - (-1) = 3(x - 2)$."), ("3*x + 7", "Check the point: at $x = 2$, $y$ must be $-1$.")],
        [], "")
    item("parallel-perpendicular", 4).num(
        "What is the slope of a line perpendicular to $y = \\frac{2}{5}x - 1$?", "-5/2", "-1/Rational(2,5)",
        [("2/5", "That slope is parallel."), ("5/2", "Flip it and change the sign.")], [], "")
    # --- Unit 6: systems ---
    item("systems-by-graphing", 4).mc(
        "Where do the lines $y = x + 1$ and $y = -x + 5$ cross?",
        [("$(2, 3)$", ""), ("$(3, 2)$", "Check: at $x = 3$, $y = x + 1$ gives $4$."),
         ("$(0, 1)$", "That point is only on the first line."), ("$(5, 0)$", "That point is on neither line.")],
        0, [], "")
    item("systems-by-substitution", 4).num(
        "Solve: $y = 2x - 1$ and $3x + y = 14$. What is $x$?", 3, "solve(Eq(3*x + 2*x - 1, 14), x)",
        [("13/5", "Substitute the whole $2x - 1$, including the $-1$.")], [], "", equation="Eq(3*x + 2*x - 1, 14)")
    item("systems-by-elimination", 4).num(
        "Solve: $x + y = 10$ and $x - y = 4$. What is $y$?", 3, "(10 - 4)/2",
        [(7, "That is $x$.")], [], "")
    item("systems-applications", 5).num(
        "Adult tickets cost $8$ dollars and child tickets $5$ dollars. A group buys $10$ tickets for $71$ dollars. How many adult tickets?",
        7, "solve(Eq(8*a + 5*(10 - a), 71), a)",
        [(3, "That is the number of child tickets.")], [], "")

    # --- Algebra 2: exponents, polynomials, factoring ---
    item("multiply-divide-powers", 4).expr("Simplify $3x^2 \\cdot 4x^5$.", "12*x**7", "3*x**2*4*x**5",
        [("12*x**10", "The exponents add.")], [], "", form="simplified")
    item("powers-of-powers", 4).expr("Simplify $(2x^3)^4$.", "16*x**12", "(2*x**3)**4",
        [("2*x**12", "The $2$ gets the power too.")], [], "", form="simplified")
    item("negative-exponents", 4).num("What is $4^{-2}$? Enter a fraction.", "1/16", "4**(-2)",
        [(-16, "A negative exponent means divide.")], [], "")
    item("add-subtract-polynomials", 4).expr("Subtract: $(4x^2 + x) - (x^2 - 6x)$.", "3*x**2 + 7*x", "(4*x**2 + x) - (x**2 - 6*x)",
        [("3*x**2 - 5*x", "Both signs flip.")], [], "", form="expanded")
    item("multiply-polynomials", 5).expr("Expand $(x + 6)(x - 2)$.", "x**2 + 4*x - 12", "(x + 6)*(x - 2)",
        [("x**2 - 12", "The middle terms count too.")], [], "", form="expanded")
    item("special-products", 5).expr("Expand $(x - 7)^2$.", "x**2 - 14*x + 49", "(x - 7)**2",
        [("x**2 + 49", "The middle terms count too.")], [], "", form="expanded")
    item("factor-gcf", 5).expr("Factor $8x^2 + 12x$ completely.", "4*x*(2*x + 3)", "8*x**2 + 12*x",
        [("4*x*(2*x + 12)", "Divide the $12$ too.")], [], "", form="factored")
    item("factor-trinomials", 5).expr("Factor $x^2 + 3x - 18$.", "(x + 6)*(x - 3)", "x**2 + 3*x - 18",
        [("(x - 6)*(x + 3)", "Check the signs.")], [], "", form="factored")
    item("difference-of-squares", 5).expr("Factor $9x^2 - 16$.", "(3*x + 4)*(3*x - 4)", "9*x**2 - 16",
        [("(3*x - 4)**2", "One plus, one minus.")], [], "", form="factored")
    item("factor-leading-coefficient", 5).expr("Factor $2x^2 + 11x + 5$.", "(2*x + 1)*(x + 5)", "2*x**2 + 11*x + 5",
        [("(2*x + 5)*(x + 1)", "Check the middle term.")], [], "", form="factored")
    item("solve-by-factoring", 5).num("Solve $x^2 - 3x - 28 = 0$. What is the positive solution?", 7, "solve(x**2 - 3*x - 28, x)[1]",
        [(4, "Check the signs."), (-4, "That is the negative one.")], [], "")

    # --- Algebra 2: functions, quadratics ---
    item("function-notation", 5).num("$f(x) = 2x^2 - 5$. Find $f(-3)$.", 13, "2*(-3)**2 - 5",
        [(-23, "$(-3)^2$ is positive.")], [], "")
    item("domain-range", 5).num("Which number is not in the domain of $f(x) = \\frac{7}{x + 4}$?", -4, "solve(Eq(x + 4, 0), x)",
        [(4, "Check the sign.")], [], "")
    item("function-shifts", 5).expr("The graph of $y = x^2$ moves right $4$ and down $1$. What is its new equation? $y = $ ?", "(x - 4)**2 - 1", "(x - (4))**2 - 1",
        [("(x + 4)**2 - 1", "Right means subtract inside.")], [], "")
    item("inverse-functions", 5).expr("$f(x) = 3x - 6$. Find $f^{-1}(x)$.", "(x + 6)/3", "solve(Eq(x, 3*y - 6), y)",
        [("x/3 + 6", "Divide everything by $3$.")], [], "")
    item("parabolas", 5).num("What is the $x$-value of the vertex of $y = x^2 - 10x + 7$?", 5, "-(-10)/(2*1)",
        [(-5, "Check the sign."), (10, "Divide by $2$.")], [], "")
    item("vertex-form", 5).num("What is the smallest value of $y = (x - 6)^2 + 3$?", 3, "(6 - 6)**2 + 3",
        [(6, "That is where it happens.")], [], "")
    item("solve-by-square-roots", 5).num("Solve $(x + 2)^2 = 49$. What is the positive solution?", 5, "solve(Eq((x + 2)**2, 49), x)[1]",
        [(7, "Subtract the $2$."), (-9, "That is the negative one.")], [], "")
    item("completing-the-square", 5).num("What number completes the square? $x^2 - 12x + {?}$", 36, "(-12/2)**2",
        [(144, "Halve it first."), (-6, "Square it.")], [], "")
    item("quadratic-formula", 5).num("Solve $2x^2 + 5x - 3 = 0$. What is the positive solution?", "1/2", "solve(2*x**2 + 5*x - 3, x)[1]",
        [(-3, "That is the negative one.")], [], "")

    problems = []
    for skill, difficulty, L in ITEMS:
        step = L.steps[0]
        step["id"] = f"pl-{skill}"
        step["feedback"] = {"correct": "", "incorrect": ""}
        problems.append({"id": step["id"], "skillId": skill, "difficulty": difficulty, "step": step})
    return problems


if __name__ == "__main__":
    problems = build()
    known = {sid for sid in load_skills()["by_id"] if (CONTENT / f"{sid}.json").exists()}
    missing = known - {p["skillId"] for p in problems}
    if missing:
        sys.exit(f"no placement item for: {sorted(missing)}")
    write_json(PROBLEMS / "placement.json", {"pool": "placement", "problems": problems})
    print(f"wrote {len(problems)} placement items")
