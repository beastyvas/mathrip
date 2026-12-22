"""Hand-written lessons for Algebra 2, unit 2 (Polynomials). Original content.

Run: python pipeline/lessons_src/a2_polynomials.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402


def add_subtract_polynomials() -> Lesson:
    L = Lesson("add-subtract-polynomials", "Sort the pile",
               "Add and subtract polynomials by combining terms with the same power.")
    L.mc("You have $3$ big square tiles, $2$ strips and $5$ small cubes. A friend adds $1$ big square, $4$ strips and $2$ cubes. What's in the pile?",
         [("$4$ squares, $6$ strips, $7$ cubes", ""), ("$17$ squares", "Different shapes don't merge into one kind."),
          ("$4$ squares, $6$ strips, $10$ cubes", "Add the cubes: $5 + 2$.")],
         0, ["Count each shape on its own.", "$3 + 1$, $2 + 4$, $5 + 2$."],
         "Same shapes go together: $4$ squares, $6$ strips, $7$ cubes.")
    L.explain("That pile is a **polynomial**: call a square $x^2$, a strip $x$ and a cube $1$.\n\n"
              "$$\\begin{aligned}&(3x^2 + 2x + 5) + (x^2 + 4x + 2) \\\\ &= 4x^2 + 6x + 7\\end{aligned}$$\n\nOnly **like terms** combine: same letter, **same power**. The exponents don't change, you're just counting tiles.")
    L.expr("Add: $(2x^2 + 3x) + (5x^2 + x)$.", "7*x**2 + 4*x", "(2*x**2 + 3*x) + (5*x**2 + x)",
           [("7*x**4 + 4*x**2", "Adding counts tiles. The exponents stay the same."), ("7*x**2 + 3*x", "The lone $x$ is $1x$.")],
           ["$x^2$ terms: $2 + 5$.", "$x$ terms: $3 + 1$."],
           "$7x^2 + 4x$.", form="expanded")
    L.expr("Add: $(x^2 - 4x + 6) + (3x^2 + x - 8)$.", "4*x**2 - 3*x - 2", "(x**2 - 4*x + 6) + (3*x**2 + x - 8)",
           [("4*x**2 - 5*x - 2", "$-4x + x = -3x$."), ("4*x**2 - 3*x + 14", "$6 - 8 = -2$.")],
           ["Go power by power: $x^2$, then $x$, then plain numbers.", "$-4 + 1$ and $6 - 8$."],
           "$4x^2$, then $-4x + x = -3x$, then $6 - 8 = -2$.", form="expanded")
    L.tf("True or false: $3x^2 + 2x = 5x^3$.", False,
         "They're different shapes: squares and strips don't combine.", "Right: $x^2$ and $x$ are not like terms, so it's already done.",
         ["Test $x = 1$: is $3 + 2 = 5$? Now test $x = 2$.", "At $x = 2$: $12 + 4 = 16$, but $5 \\cdot 8 = 40$."],
         "Different powers can't be combined. $3x^2 + 2x$ is as simple as it gets.")
    L.explain("**Subtracting** takes away the whole bracket, so the minus hits **every** term inside:\n\n"
              "$$\\begin{aligned}&(5x^2 + 3x) - (2x^2 - 4x) \\\\ &= 5x^2 + 3x - 2x^2 + 4x\\end{aligned}$$\n\nSee how $-4x$ became $+4x$? Flip every sign, then combine.")
    L.mc("Which one is $-(x^2 - 6x + 1)$?",
         [("$-x^2 + 6x - 1$", ""), ("$-x^2 - 6x + 1$", "Every sign flips, not only the first."), ("$x^2 + 6x - 1$", "The first term flips too.")],
         0, ["Flip each sign.", "$-6x$ becomes $+6x$."],
         "All three signs flip: $-x^2 + 6x - 1$.")
    L.expr("Subtract: $(5x^2 + 3x) - (2x^2 - 4x)$.", "3*x**2 + 7*x", "(5*x**2 + 3*x) - (2*x**2 - 4*x)",
           [("3*x**2 - x", "Minus a minus is plus: $3x + 4x$."), ("7*x**2 + 7*x", "$5x^2 - 2x^2$.")],
           ["Flip the signs in the second bracket.", "$5x^2 - 2x^2$ and $3x + 4x$."],
           "$5x^2 + 3x - 2x^2 + 4x = 3x^2 + 7x$.", form="expanded")
    L.expr("Subtract: $(x^2 + 2x - 3) - (4x^2 - x + 5)$.", "-3*x**2 + 3*x - 8", "(x**2 + 2*x - 3) - (4*x**2 - x + 5)",
           [("-3*x**2 + x - 8", "$2x - (-x) = 2x + x$."), ("-3*x**2 + 3*x + 2", "$-3 - 5 = -8$.")],
           ["After flipping: $x^2 + 2x - 3 - 4x^2 + x - 5$.", "Combine each power."],
           "$x^2 - 4x^2 = -3x^2$, $2x + x = 3x$, $-3 - 5 = -8$.", form="expanded")
    L.expr("**Transfer.** A shop earns $6x^2 + 40x$ dollars and spends $2x^2 + 15x + 30$ dollars. Write the profit.",
           "4*x**2 + 25*x - 30", "(6*x**2 + 40*x) - (2*x**2 + 15*x + 30)",
           [("4*x**2 + 25*x + 30", "The $30$ is spent, so it's taken away."), ("8*x**2 + 55*x + 30", "Profit is earned minus spent.")],
           ["Profit = earned $-$ spent.", "Take away all three spending terms."],
           "$6x^2 - 2x^2 = 4x^2$, $40x - 15x = 25x$, and $-30$.", form="expanded")
    return L


def multiply_polynomials() -> Lesson:
    L = Lesson("multiply-polynomials", "Fill the box",
               "Multiply polynomials by making sure every term meets every other term.")
    L.num("A room is $10 + 2$ metres wide and $10 + 3$ metres long. Split the floor into four rectangles: $10 \\cdot 10$, $10 \\cdot 3$, $2 \\cdot 10$ and $2 \\cdot 3$. What's the total area?",
          156, "10*10 + 10*3 + 2*10 + 2*3",
          [(106, "That's only two of the four rectangles."), (150, "Don't forget the little $2 \\cdot 3$ corner.")],
          ["$100 + 30 + 20 + 6$.", "Check: it should equal $12 \\cdot 13$."],
          "$100 + 30 + 20 + 6 = 156 = 12 \\cdot 13$. All four pieces count.")
    L.explain("Letters work exactly the same. Draw a **box** with one factor on each side:\n\n"
              "$$\\begin{aligned}&(x + 2)(x + 3) \\\\ &= \\underbrace{x^2}_{x \\cdot x} + \\underbrace{3x}_{x \\cdot 3} + \\underbrace{2x}_{2 \\cdot x} + \\underbrace{6}_{2 \\cdot 3} \\\\ &= x^2 + 5x + 6\\end{aligned}$$\n\nFour boxes, four products. Then combine like terms.")
    L.expr("Warm up with one row. Expand $2x(x + 5)$.", "2*x**2 + 10*x", "2*x*(x + 5)",
           [("2*x**2 + 5", "The $2x$ multiplies the $5$ too."), ("2*x + 10*x", "$2x \\cdot x = 2x^2$.")],
           ["$2x \\cdot x$ and $2x \\cdot 5$.", "$x \\cdot x = x^2$."],
           "$2x \\cdot x = 2x^2$ and $2x \\cdot 5 = 10x$.", form="expanded")
    L.expr("Expand $(x + 4)(x + 2)$.", "x**2 + 6*x + 8", "(x + 4)*(x + 2)",
           [("x**2 + 8", "That's two of the four boxes. You also need $2x$ and $4x$."), ("x**2 + 8*x + 8", "The middle terms add: $2x + 4x$."), ("x**2 + 6*x + 6", "The last box is $4 \\cdot 2$.")],
           ["The four boxes: $x^2$, $2x$, $4x$, $8$.", "Combine $2x + 4x$."],
           "$x^2 + 2x + 4x + 8 = x^2 + 6x + 8$.", form="expanded")
    L.blanks("Fill in the blanks.", "$(x + 3)(x + 7) = x^2 +$ [] $x +$ []", ["$10$", "$21$", "$20$", "$4$"], [0, 1],
             ["Middle: $7x + 3x$.", "Last: $3 \\cdot 7$."],
             "$7x + 3x = 10x$ and $3 \\cdot 7 = 21$.")
    L.expr("Now with a minus. Expand $(x - 3)(x + 5)$.", "x**2 + 2*x - 15", "(x - 3)*(x + 5)",
           [("x**2 + 8*x - 15", "The middle boxes are $5x$ and $-3x$."), ("x**2 + 2*x + 15", "$-3 \\cdot 5$ is negative."), ("x**2 - 15", "Don't skip the middle boxes: $5x$ and $-3x$.")],
           ["Keep the sign with its number: $-3$ goes on the side of the box.", "$5x - 3x$ and $-3 \\cdot 5$."],
           "$x^2 + 5x - 3x - 15 = x^2 + 2x - 15$.", form="expanded")
    L.expr("Expand $(x - 2)(x - 6)$.", "x**2 - 8*x + 12", "(x - 2)*(x - 6)",
           [("x**2 - 8*x - 12", "Negative times negative is positive."), ("x**2 + 8*x + 12", "The middle boxes are $-6x$ and $-2x$.")],
           ["$-6x$ and $-2x$ in the middle.", "$(-2)(-6) = ?$"],
           "$x^2 - 6x - 2x + 12 = x^2 - 8x + 12$.", form="expanded")
    L.expr("Expand $(2x + 1)(x + 3)$.", "2*x**2 + 7*x + 3", "(2*x + 1)*(x + 3)",
           [("2*x**2 + 5*x + 3", "$2x \\cdot 3 = 6x$, plus $1 \\cdot x$."), ("2*x**2 + 3", "The middle boxes are $6x$ and $x$.")],
           ["$2x \\cdot x$, $2x \\cdot 3$, $1 \\cdot x$, $1 \\cdot 3$.", "$6x + x$."],
           "$2x^2 + 6x + x + 3 = 2x^2 + 7x + 3$.", form="expanded")
    L.explain("Bigger brackets just mean a bigger box. $(x + 2)(x^2 + 3x + 1)$ is $2$ by $3$, so there are **six** products before you combine.")
    L.expr("Expand $(x + 2)(x^2 + 3x + 1)$.", "x**3 + 5*x**2 + 7*x + 2", "(x + 2)*(x**2 + 3*x + 1)",
           [("x**3 + 3*x**2 + x + 2", "The $2$ has to multiply all three terms."), ("x**3 + 5*x**2 + 6*x + 2", "$x$ terms: $x \\cdot 1$ and $2 \\cdot 3x$.")],
           ["Row $x$: $x^3 + 3x^2 + x$. Row $2$: $2x^2 + 6x + 2$.", "Add matching powers."],
           "$x^3 + 3x^2 + x + 2x^2 + 6x + 2 = x^3 + 5x^2 + 7x + 2$.", form="expanded")
    L.expr("**Transfer.** A photo is $x$ by $x + 4$. A frame makes both sides $2$ longer: $(x + 2)(x + 6)$. Write the framed area, expanded.",
           "x**2 + 8*x + 12", "(x + 2)*(x + 6)",
           [("x**2 + 12", "The middle boxes are $6x$ and $2x$."), ("x**2 + 4*x + 12", "$6x + 2x = 8x$.")],
           ["Four boxes: $x^2$, $6x$, $2x$, $12$.", "Combine the middle."],
           "$x^2 + 6x + 2x + 12 = x^2 + 8x + 12$.", form="expanded")
    return L


def special_products() -> Lesson:
    L = Lesson("special-products", "Two shortcuts",
               "Spot the patterns in squares and in sum-times-difference products.")
    L.expr("Expand $(x + 3)^2$. It means $(x + 3)(x + 3)$.", "x**2 + 6*x + 9", "(x + 3)**2",
           [("x**2 + 9", "There are four boxes. The two middle ones are both $3x$."), ("x**2 + 3*x + 9", "There are two middle boxes, $3x$ and $3x$.")],
           ["Fill the box: $x^2$, $3x$, $3x$, $9$.", "$3x + 3x$."],
           "$x^2 + 3x + 3x + 9 = x^2 + 6x + 9$.", form="expanded")
    L.explain("In a **perfect square** the two middle boxes are always the same, so you get **double**:\n\n"
              "$$(a + b)^2 = a^2 + 2ab + b^2$$\n\nSquare the first, double the product, square the last.")
    L.expr("Expand $(x + 5)^2$.", "x**2 + 10*x + 25", "(x + 5)**2",
           [("x**2 + 25", "The middle is missing: double $5x$."), ("x**2 + 5*x + 25", "Double it: $2 \\cdot 5x$.")],
           ["First squared, last squared.", "Middle: $2 \\cdot x \\cdot 5$."],
           "$x^2 + 2 \\cdot 5x + 25 = x^2 + 10x + 25$.", form="expanded")
    L.expr("Expand $(x - 4)^2$.", "x**2 - 8*x + 16", "(x - 4)**2",
           [("x**2 - 8*x - 16", "$(-4)(-4)$ is positive."), ("x**2 - 16", "Don't lose the middle: $-4x - 4x$."), ("x**2 + 8*x + 16", "The middle keeps the minus.")],
           ["Middle: $-4x$ twice.", "$(-4)^2 = 16$."],
           "$x^2 - 8x + 16$. The last term of a square is always positive.", form="expanded")
    L.expr("Expand $(3x + 2)^2$.", "9*x**2 + 12*x + 4", "(3*x + 2)**2",
           [("3*x**2 + 12*x + 4", "$(3x)^2 = 9x^2$."), ("9*x**2 + 6*x + 4", "Double the middle: $2 \\cdot 3x \\cdot 2$."), ("9*x**2 + 4", "The middle boxes are $6x$ and $6x$.")],
           ["$(3x)^2 = 9x^2$.", "$2 \\cdot 3x \\cdot 2 = 12x$."],
           "$9x^2 + 12x + 4$.", form="expanded")
    L.expr("Now something different. Expand $(x + 6)(x - 6)$.", "x**2 - 36", "(x + 6)*(x - 6)",
           [("x**2 + 36", "$6 \\cdot (-6)$ is negative."), ("x**2 - 12*x - 36", "The middle boxes are $-6x$ and $+6x$.")],
           ["Middle boxes: $-6x$ and $+6x$.", "What do they add to?"],
           "$x^2 - 6x + 6x - 36$. The middle cancels, leaving $x^2 - 36$.", form="expanded")
    L.explain("Same two things, once with **plus** and once with **minus**: the middle always cancels.\n\n"
              "$$(a + b)(a - b) = a^2 - b^2$$\n\nThat's called a **difference of squares**. It comes back when you factor.")
    L.expr("Expand $(2x - 5)(2x + 5)$.", "4*x**2 - 25", "(2*x - 5)*(2*x + 5)",
           [("2*x**2 - 25", "$(2x)^2 = 4x^2$."), ("4*x**2 + 25", "$-5 \\cdot 5 = -25$."), ("4*x**2 - 20*x - 25", "The middle boxes cancel here.")],
           ["$(2x)^2$ minus $5^2$.", "$(2x)^2 = 4x^2$."],
           "$(2x)^2 - 5^2 = 4x^2 - 25$.", form="expanded")
    L.match("Match each product to what it expands to.",
            [("$(x + 4)^2$", "$x^2 + 8x + 16$"), ("$(x - 4)^2$", "$x^2 - 8x + 16$"), ("$(x + 4)(x - 4)$", "$x^2 - 16$"), ("$(x + 2)(x + 8)$", "$x^2 + 10x + 16$")],
            [2, 3, 0, 1], ["Squares have a doubled middle.", "Plus times minus has no middle."],
            "The square of a sum, the square of a difference, a difference of squares, and an ordinary product.")
    L.num("**Transfer.** Use the pattern to do $21 \\cdot 19$ in your head: it's $(20 + 1)(20 - 1)$.",
          399, "20**2 - 1**2", [(401, "It's $20^2$ minus $1^2$."), (400, "Take away $1^2$.")],
          ["$20^2 - 1^2$.", "$400 - 1$."],
          "$20^2 - 1^2 = 400 - 1 = 399$.")
    return L


LESSONS = [add_subtract_polynomials, multiply_polynomials, special_products]


if __name__ == "__main__":
    for make in LESSONS:
        lesson = make()
        write_json(PIPELINE / "drafts" / f"{lesson.skill_id}.json", lesson.to_dict())
        print("wrote", lesson.skill_id, len(lesson.steps), "steps")
