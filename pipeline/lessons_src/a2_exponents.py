"""Hand-written lessons for Algebra 2, unit 1 (Exponents). Original content.

Run: python pipeline/lessons_src/a2_exponents.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402


def multiply_divide_powers() -> Lesson:
    L = Lesson("multiply-divide-powers", "Count the copies",
               "Multiply and divide powers of the same base by counting how many copies there are.")
    L.num("A video gets shared. Every day the number of views is multiplied by $2$. After $3$ days it has been multiplied by $2^3$. "
          "It keeps going for $4$ more days, so multiply by $2^4$ too. How many $2$'s got multiplied in total?",
          7, "3 + 4", [(12, "$3$ copies and then $4$ more copies: put them together, don't multiply."),
                       (128, "That's the size of the multiplier. The question asks how many $2$'s.")],
          ["$2^3$ is three $2$'s: $2 \\cdot 2 \\cdot 2$.", "Three $2$'s and then four more."],
          "$2^3 \\cdot 2^4 = (2 \\cdot 2 \\cdot 2)(2 \\cdot 2 \\cdot 2 \\cdot 2) = 2^7$. Seven copies.")
    L.explain("An exponent **counts copies**: $x^4$ means $x \\cdot x \\cdot x \\cdot x$.\n\n"
              "So when you multiply powers of the **same base**, you just add up the copies:\n\n$$x^3 \\cdot x^4 = x^{3+4} = x^7$$")
    L.expr("Simplify $x^2 \\cdot x^5$.", "x**7", "x**2*x**5",
           [("x**10", "Add the exponents: $2$ copies and $5$ more copies."), ("2*x**7", "There's no $2$ in front: it's $7$ copies of $x$ multiplied.")],
           ["$x^2$ is two $x$'s. $x^5$ is five $x$'s.", "How many $x$'s altogether?"],
           "$2 + 5 = 7$ copies, so $x^7$.", form="simplified")
    L.expr("Simplify $x \\cdot x^6$.", "x**7", "x*x**6",
           [("x**6", "The lone $x$ counts too: it's $x^1$.")],
           ["$x$ with no exponent is $x^1$.", "$1 + 6$."],
           "$x^1 \\cdot x^6 = x^7$.", form="simplified")
    L.expr("Simplify $2x^3 \\cdot 5x^4$.", "10*x**7", "2*x**3*5*x**4",
           [("7*x**7", "The numbers in front multiply: $2 \\cdot 5$."), ("10*x**12", "Exponents add: $3 + 4$.")],
           ["Numbers with numbers: $2 \\cdot 5$.", "Letters with letters: $x^3 \\cdot x^4$."],
           "$2 \\cdot 5 = 10$ and $x^3 \\cdot x^4 = x^7$, so $10x^7$.", form="simplified")
    L.explain("**Dividing** takes copies away. Each $x$ on the bottom cancels one on top:\n\n"
              "$$\\frac{x^5}{x^2} = \\frac{\\cancel{x}\\cdot\\cancel{x}\\cdot x \\cdot x \\cdot x}{\\cancel{x}\\cdot\\cancel{x}} = x^3$$\n\nSame base: **subtract** the exponents.")
    L.expr("Simplify $\\frac{x^7}{x^3}$.", "x**4", "x**7/x**3",
           [("x**10", "Dividing removes copies. Subtract."), ("x**(7/3)", "Subtract the exponents, don't divide them.")],
           ["Three of the seven $x$'s cancel.", "$7 - 3$."],
           "$7 - 3 = 4$ copies are left: $x^4$.", form="simplified")
    L.expr("Simplify $\\frac{12x^9}{4x^2}$.", "3*x**7", "12*x**9/(4*x**2)",
           [("8*x**7", "The numbers divide: $12 \\div 4$."), ("3*x**11", "Dividing subtracts exponents: $9 - 2$.")],
           ["Numbers: $12 \\div 4$.", "Letters: $9 - 2$ copies left."],
           "$12 \\div 4 = 3$ and $x^{9-2} = x^7$, so $3x^7$.", form="simplified")
    L.tf("True or false: $x^2 + x^3 = x^5$.", False,
         "Try $x = 2$: $4 + 8 = 12$, but $2^5 = 32$.", "Right. The rule is for multiplying, not adding.",
         ["Test it with $x = 2$.", "$2^2 + 2^3 = 4 + 8$. Is that $2^5 = 32$?"],
         "Adding doesn't join the copies into one product. $x^2 + x^3$ can't be simplified: they aren't like terms.")
    L.match("Match each one to its simplified form.",
            [("$x^4 \\cdot x^2$", "$x^6$"), ("$x^8 / x^4$", "$x^4$"), ("$3x \\cdot x^2$", "$3x^3$"), ("$6x^5 / 2$", "$3x^5$")],
            [2, 0, 3, 1], ["Multiplying adds exponents; dividing subtracts them.", "In the last one only the number changes."],
            "$4 + 2 = 6$; $8 - 4 = 4$; $1 + 2 = 3$; and $6 \\div 2 = 3$ with $x^5$ untouched.")
    L.expr("**Transfer.** A box is $x$ wide, $2x$ long and $3x^2$ tall. Write its volume.", "6*x**4", "x*2*x*3*x**2",
           [("6*x**2", "Count every $x$: one, one and two."), ("5*x**4", "The numbers multiply: $2 \\cdot 3$.")],
           ["Volume is width times length times height.", "$x \\cdot x \\cdot x^2$ has how many $x$'s?"],
           "$x \\cdot 2x \\cdot 3x^2 = 6x^4$.", form="simplified")
    return L


def powers_of_powers() -> Lesson:
    L = Lesson("powers-of-powers", "Copies of copies",
               "Raise a power to another power by multiplying the exponents.")
    L.num("One tray holds $x \\cdot x \\cdot x$, which is $x^3$. You multiply $4$ whole trays together: $(x^3)^4$. How many $x$'s is that?",
          12, "3*4", [(7, "Each of the $4$ trays has $3$. That's $3 + 3 + 3 + 3$."), (81, "Count the $x$'s: $4$ groups of $3$.")],
          ["Each tray has $3$ of them.", "$4$ trays of $3$."],
          "$4$ groups of $3$ is $12$, so $(x^3)^4 = x^{12}$.")
    L.explain("A **power of a power** is groups of copies, so the exponents **multiply**:\n\n$$(x^3)^4 = x^{3 \\cdot 4} = x^{12}$$\n\n"
              "Compare: $x^3 \\cdot x^4$ is $3$ copies and then $4$ more, so those **add**.")
    L.expr("Simplify $(x^2)^3$.", "x**6", "(x**2)**3",
           [("x**5", "That's $x^2 \\cdot x^3$. Here it's $3$ groups of $2$."), ("x**8", "Multiply: $2 \\cdot 3$.")],
           ["$(x^2)^3 = x^2 \\cdot x^2 \\cdot x^2$.", "$3$ groups of $2$."],
           "$x^2 \\cdot x^2 \\cdot x^2 = x^6$.", form="simplified")
    L.mc("Which one equals $x^{10}$?",
         [("$(x^2)^5$", ""), ("$x^2 \\cdot x^5$", "That adds: $x^7$."), ("$(x^5)^5$", "That's $x^{25}$."), ("$x^5 + x^5$", "That's $2x^5$: two of the same thing added.")],
         0, ["Brackets with a power outside: multiply.", "$2 \\cdot 5 = ?$"],
         "$(x^2)^5 = x^{2 \\cdot 5} = x^{10}$.")
    L.num("What does $(3 \\cdot 2)^2$ equal?", 36, "(3*2)**2",
          [(18, "The $2$ outside squares **both** numbers: $3^2 \\cdot 2^2 = 9 \\cdot 4$."), (12, "$(3 \\cdot 2)^2$ means $6 \\cdot 6$.")],
          ["Inside first: $3 \\cdot 2 = 6$.", "$6 \\cdot 6$."],
          "$6^2 = 36$. And $3^2 \\cdot 2^2 = 9 \\cdot 4 = 36$ too: the power reaches every factor.")
    L.explain("The outside power hits **everything multiplied** inside the brackets, numbers included:\n\n"
              "$$(2x^4)^3 = 2^3 \\cdot (x^4)^3 = 8x^{12}$$\n\nForgetting the number is the classic slip.")
    L.expr("Simplify $(3x)^2$.", "9*x**2", "(3*x)**2",
           [("3*x**2", "The $3$ is inside the brackets, so it gets squared too."), ("6*x**2", "$3^2$ is $3 \\cdot 3$, not $3 \\cdot 2$.")],
           ["$(3x)(3x)$.", "$3 \\cdot 3$ and $x \\cdot x$."],
           "$(3x)(3x) = 9x^2$.", form="simplified")
    L.expr("Simplify $(2x^4)^3$.", "8*x**12", "(2*x**4)**3",
           [("2*x**12", "Cube the $2$ as well."), ("6*x**12", "$2^3 = 2 \\cdot 2 \\cdot 2 = 8$."), ("8*x**7", "Power of a power: multiply $4 \\cdot 3$.")],
           ["$2^3 = ?$", "$(x^4)^3 = x^{4 \\cdot 3}$."],
           "$2^3 = 8$ and $x^{12}$, so $8x^{12}$.", form="simplified")
    L.expr("Simplify $(-5x^3)^2$.", "25*x**6", "(-5*x**3)**2",
           [("-25*x**6", "$(-5)(-5)$ is positive."), ("25*x**5", "$(x^3)^2$: multiply the exponents."), ("-10*x**6", "$(-5)^2$ is $(-5)(-5)$.")],
           ["$(-5)(-5) = ?$", "$(x^3)^2 = x^{3 \\cdot 2}$."],
           "$(-5)^2 = 25$ and $(x^3)^2 = x^6$, so $25x^6$.", form="simplified")
    L.tf("True or false: $(x + 3)^2 = x^2 + 9$.", False,
         "Try $x = 1$: $(1 + 3)^2 = 16$, but $1 + 9 = 10$.", "Right. The power rule is for things **multiplied**, not added.",
         ["Test $x = 1$ on both sides.", "$4^2 = 16$, and $1 + 9 = 10$."],
         "A power only splits across multiplication. For a sum you have to multiply $(x+3)(x+3)$ out, which is coming in the next unit.")
    L.expr("**Transfer.** A square photo has side $4x^2$. Write its area.", "16*x**4", "(4*x**2)**2",
           [("4*x**4", "Square the $4$ too."), ("8*x**4", "$4^2 = 16$."), ("16*x**2", "$(x^2)^2 = x^4$.")],
           ["Area is side squared: $(4x^2)^2$.", "$4^2$ and $(x^2)^2$."],
           "$(4x^2)^2 = 16x^4$.", form="simplified")
    return L


def negative_exponents() -> Lesson:
    L = Lesson("negative-exponents", "Below zero",
               "Read zero and negative exponents as dividing, and rewrite them as fractions.")
    L.mc("Look at the pattern: $2^3 = 8$, $2^2 = 4$, $2^1 = 2$. Each step down divides by $2$. What should $2^0$ be?",
         [("$1$", ""), ("$0$", "Follow the pattern: $8, 4, 2, \\ldots$ and divide by $2$ again."), ("$-2$", "Dividing $2$ by $2$ doesn't go negative.")],
         0, ["$8 \\to 4 \\to 2 \\to ?$", "Divide $2$ by $2$."],
         "$2 \\div 2 = 1$, so $2^0 = 1$.")
    L.num("Keep going one more step. What is $2^{-1}$?", "1/2", "2**(-1)",
          [(-2, "The exponent went negative, not the number. Divide $1$ by $2$."), (-1, "Divide $1$ by $2$."), (0, "Half of $1$ isn't $0$.")],
          ["$2^0 = 1$. The next step divides by $2$ again.", "$1 \\div 2$."],
          "$1 \\div 2 = \\frac{1}{2}$. The numbers get smaller, but never negative.")
    L.explain("Two rules, straight from the pattern:\n\n$$x^0 = 1 \\qquad x^{-n} = \\frac{1}{x^n}$$\n\n"
              "(for any $x$ except $0$). A **negative exponent means divide**. It says which side of the fraction bar the copies are on, not that the answer is negative.")
    L.num("What is $5^{-2}$? Enter a fraction.", "1/25", "5**(-2)",
          [(-25, "A negative exponent flips it: $\\frac{1}{5^2}$."), ("1/10", "$5^2 = 25$, not $10$."), (-10, "It isn't $5 \\cdot (-2)$.")],
          ["Flip it: $\\frac{1}{5^2}$.", "$5^2 = 25$."],
          "$5^{-2} = \\frac{1}{5^2} = \\frac{1}{25}$.")
    L.num("What is $7^0 + 3$?", 4, "7**0 + 3",
          [(3, "$7^0$ is $1$, not $0$."), (10, "$7^0$ is $1$, not $7$.")],
          ["Anything except $0$ to the power $0$ is the same number.", "$1 + 3$."],
          "$7^0 = 1$, so $1 + 3 = 4$.")
    L.expr("Write $x^{-3}$ with a positive exponent.", "1/x**3", "x**(-3)",
           [("-x**3", "The minus tells you to flip it, not to make it negative."), ("x**3", "Flip it: the $x$'s go on the bottom.")],
           ["$x^{-n} = \\frac{1}{x^n}$.", "Three $x$'s on the bottom."],
           "$x^{-3} = \\frac{1}{x^3}$.", form="positive")
    L.expr("Write $4x^{-2}$ with a positive exponent.", "4/x**2", "4*x**(-2)",
           [("1/(4*x**2)", "Only the $x$ has the exponent. The $4$ stays on top."), ("-4*x**2", "The exponent is negative, not the $4$.")],
           ["The $-2$ belongs to the $x$ only.", "The $4$ stays put; $x^2$ goes to the bottom."],
           "$4 \\cdot \\frac{1}{x^2} = \\frac{4}{x^2}$.", form="positive")
    L.explain("The add and subtract rules still work with negatives:\n\n$$\\frac{x^2}{x^5} = x^{2-5} = x^{-3} = \\frac{1}{x^3}$$\n\n"
              "That makes sense: five on the bottom, two cancel, **three are left on the bottom**.")
    L.expr("Simplify $x^5 \\cdot x^{-2}$.", "x**3", "x**5*x**(-2)",
           [("x**7", "$5 + (-2)$, not $5 + 2$."), ("x**(-10)", "Same base: add the exponents.")],
           ["Same base: add.", "$5 + (-2)$."],
           "$5 + (-2) = 3$, so $x^3$.", form="simplified")
    L.match("Match each to its value.",
            [("$3^{-2}$", "$1/9$"), ("$3^0$", "$1$"), ("$2^{-3}$", "$1/8$"), ("$10^{-1}$", "$1/10$")],
            [3, 0, 1, 2], ["Negative exponents flip.", "$3^2 = 9$ and $2^3 = 8$."],
            "$\\frac{1}{9}$, $1$, $\\frac{1}{8}$ and $\\frac{1}{10}$.")
    L.num("**Transfer.** A phone's sound volume is cut in half each time you tap. After $4$ taps it's at $2^{-4}$ of where it started. What fraction is that?",
          "1/16", "2**(-4)", [("1/8", "Four halvings: $2 \\cdot 2 \\cdot 2 \\cdot 2$."), (-16, "It's a small positive piece, not a negative.")],
          ["$2^{-4} = \\frac{1}{2^4}$.", "$2^4 = 16$."],
          "$\\frac{1}{2^4} = \\frac{1}{16}$ of the starting volume.")
    return L


LESSONS = [multiply_divide_powers, powers_of_powers, negative_exponents]

if __name__ == "__main__":
    for make in LESSONS:
        lesson = make()
        write_json(PIPELINE / "drafts" / f"{lesson.skill_id}.json", lesson.to_dict())
        print("wrote", lesson.skill_id, len(lesson.steps), "steps")
