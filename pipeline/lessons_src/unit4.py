"""Hand-written lessons for Unit 4 (Inequalities). Original content.

Run: python pipeline/lessons_src/unit4.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402


def eq(lhs: str, rhs: str) -> str:
    return f"({lhs}) - ({rhs})"


def inequality_notation() -> Lesson:
    L = Lesson("inequality-notation", "More than, less than",
               "Read and write inequalities and match them to number lines.")
    L.mc("A ride says riders must be **at least** $120$ cm tall. Which heights $h$ are allowed?",
         [("$h \\ge 120$", ""), ("$h > 120$", "\"At least\" includes exactly $120$ cm."),
          ("$h \\le 120$", "That allows short riders and blocks tall ones."),
          ("$h < 120$", "That is the opposite: shorter than $120$.")],
         0, ["Is a rider of exactly $120$ cm allowed?", "\"At least\" means $120$ or more."],
         "At least $120$ means $120$ or more: $h \\ge 120$.")
    L.explain("Four symbols compare numbers:\n\n- $x < 3$: less than $3$\n- $x \\le 3$: less than **or equal to** $3$\n- $x > 3$: greater than $3$\n- $x \\ge 3$: greater than or equal to $3$\n\n"
              "On a number line, an **open** dot means the end number is not included ($<$, $>$), and a **filled** dot means it is ($\\le$, $\\ge$).")
    L.tf("True or false: $-5 > -2$.", False,
         "On the number line $-5$ is to the left of $-2$, so it is smaller.",
         "Right: $-5$ is further left, so $-5 < -2$.",
         ["Picture both on a number line.", "Further left means smaller."],
         "$-5$ is to the left of $-2$, so $-5 < -2$. Owing $5$ dollars is worse than owing $2$.")
    L.mc("A number line has an **open** dot at $4$ and shading to the **left**. Which inequality is it?",
         [("$x < 4$", ""), ("$x \\le 4$", "A filled dot would include $4$; this dot is open."),
          ("$x > 4$", "Shading to the left means smaller numbers."),
          ("$x \\ge 4$", "Left means less than, and open means $4$ is not included.")],
         0, ["Open dot: is $4$ included?", "Left means smaller."],
         "Open dot (not included) and shading left (smaller): $x < 4$.")
    L.number_line("Show $x \\ge -2$ on the number line.", "x >= -2", "x + 2 >= 0", -6, 6,
                  ["Is $-2$ itself included? That decides the dot.", "Greater means to the right."],
                  "A filled dot at $-2$ (it is included) and shading to the right (bigger numbers).")
    L.mc("Which number is a solution of $x \\ge -1$?",
         [("$-1$", ""), ("$-3$", "$-3$ is less than $-1$."), ("$-1.5$", "$-1.5$ is left of $-1$, so it's less."),
          ("$-2$", "$-2$ is less than $-1$.")],
         0, ["$\\ge$ includes the end number.", "Which choice is $-1$ or bigger?"],
         "$x \\ge -1$ includes $-1$ itself, and every number to its right.")
    L.mc("\"The temperature stayed **below** $0$ degrees.\" Which inequality fits?",
         [("$t < 0$", ""), ("$t \\le 0$", "\"Below\" doesn't include $0$ itself."),
          ("$t > 0$", "Below zero means negative."),
          ("$t \\ge 0$", "That is zero or warmer.")],
         0, ["Below means less than.", "Is exactly $0$ below $0$?"],
         "Below $0$, not counting $0$: $t < 0$.")
    L.mc("**Transfer.** You can spend **no more than** $25$ dollars. Which inequality shows the amount $s$ you spend?",
         [("$s \\le 25$", ""), ("$s < 25$", "Spending exactly $25$ is allowed."),
          ("$s \\ge 25$", "That means $25$ or more: the opposite."),
          ("$s > 25$", "That would be over budget.")],
         0, ["Can you spend exactly $25$?", "No more than means at most."],
         "No more than $25$ means $25$ or less: $s \\le 25$.")
    L.num("**Transfer.** What is the **smallest whole number** that makes $x > 6$ true?", 7, "7",
          [(6, "$6 > 6$ is false: $6$ is equal, not greater."), (5, "$5$ is less than $6$.")],
          ["Is $6$ itself greater than $6$?", "Try the next whole number."],
          "$6$ is not greater than itself, so the smallest whole number is $7$.")
    return L


def solve_linear_inequalities() -> Lesson:
    L = Lesson("solve-linear-inequalities", "Solve it like an equation (almost)",
               "Solve linear inequalities, flipping the sign when multiplying or dividing by a negative.")
    L.mc("Solve $x + 5 > 9$.",
         [("$x > 4$", ""), ("$x > 14$", "Undo $+5$ by subtracting $5$."), ("$x < 4$", "Subtracting doesn't flip the sign."),
          ("$x = 4$", "An inequality has many solutions; the sign stays.")],
         0, ["Subtract $5$ from both sides.", "$9 - 5 = 4$; the $>$ stays."],
         "Subtract $5$: $x > 4$. Adding or subtracting never changes the direction.")
    L.explain("Solve inequalities with the same moves as equations, with **one new rule**:\n\n"
              "When you **multiply or divide by a negative number, flip the sign.**\n\n"
              "Why? $2 < 3$, but $-2 > -3$. Multiplying by $-1$ reverses the order.")
    L.num("Solve $3x \\le 12$. The answer is $x \\le \\, ?$", 4, "12/3",
          [(36, "Divide by $3$, don't multiply."), (9, "$3x$ means $3$ times $x$; divide.")],
          ["Divide both sides by $3$.", "$3$ is positive, so the sign stays."],
          "$x \\le 4$.", equation=eq("3*x", "12"))
    L.mc("Solve $-2x < 10$.",
         [("$x > -5$", ""), ("$x < -5$", "Dividing by $-2$ flips the sign."),
          ("$x > 5$", "$10 \\div (-2) = -5$."), ("$x < 5$", "Divide by $-2$ and flip.")],
         0, ["Divide both sides by $-2$.", "Dividing by a negative flips $<$ to $>$."],
         "Divide by $-2$ and flip: $x > -5$. Check $x = 0$: $-2(0) = 0 < 10$. True.")
    L.number_line("Solve $3 - 2x \\ge 9$ and show the answer on the line.", "x <= -3", "3 - 2*x >= 9", -6, 6,
                  ["Subtract $3$: $-2x \\ge 6$.", "Divide by $-2$ and flip the sign."],
                  "$-2x \\ge 6$, so $x \\le -3$: a filled dot at $-3$, shaded left.")
    L.mc("Solve $2x - 3 \\ge 7$.",
         [("$x \\ge 5$", ""), ("$x \\ge 2$", "Add $3$ first: $2x \\ge 10$."), ("$x \\le 5$", "Dividing by positive $2$ keeps the sign."),
          ("$x \\ge 10$", "That's $2x$. Divide by $2$.")],
         0, ["Add $3$: $2x \\ge 10$.", "Divide by $2$."],
         "$2x \\ge 10$, so $x \\ge 5$.")
    L.mc("Solve $5 - x > 2$.",
         [("$x < 3$", ""), ("$x > 3$", "You divide by $-1$ to get $x$, which flips the sign."),
          ("$x > -3$", "$5 - x > 2$ gives $-x > -3$, then flip: $x < 3$."), ("$x < 7$", "Subtract $5$, don't add.")],
         0, ["Subtract $5$: $-x > -3$.", "Multiply by $-1$ and flip."],
         "$-x > -3$; multiply by $-1$ and flip: $x < 3$. Check $x = 0$: $5 > 2$. True.")
    L.tf("True or false: $x = 6$ is a solution of $4x - 1 > 20$.", True,
         "Right: $4(6) - 1 = 23 > 20$.",
         "Substitute: $4(6) - 1 = 23$. Is $23 > 20$?",
         ["Put $6$ in for $x$.", "$24 - 1 = 23$."],
         "$4(6) - 1 = 23$, and $23 > 20$, so yes.")
    L.num("**Transfer.** A taxi costs $4$ dollars plus $3$ per km. With $25$ dollars, $3k + 4 \\le 25$. What's the most whole km you can ride?",
          7, "(25 - 4)/3",
          [(8, "$3 \\times 8 + 4 = 28$, over $25$."), (21, "That's the money for distance; divide by $3$.")],
          ["$3k \\le 21$.", "$k \\le 7$."],
          "$3k \\le 21$, so $k \\le 7$ km.", equation=eq("3*x + 4", "25"))
    return L


def compound_inequalities() -> Lesson:
    L = Lesson("compound-inequalities", "Between and beyond",
               "Read and solve compound inequalities joined by \"and\" or \"or\".")
    L.mc("A fridge must stay **between** $1$ and $5$ degrees, including both. Which shows the temperature $t$?",
         [("$1 \\le t \\le 5$", ""), ("$1 < t < 5$", "\"Including both\" means the ends are allowed."),
          ("$t \\le 1$ or $t \\ge 5$", "That's outside the safe range."),
          ("$5 \\le t \\le 1$", "No number is at least $5$ and at most $1$.")],
         0, ["$t$ must be at least $1$ and at most $5$.", "Both ends are included."],
         "$1 \\le t \\le 5$: $t$ is at least $1$ **and** at most $5$.")
    L.explain("**And**: both must be true. $-2 < x \\le 3$ means $x$ is between $-2$ and $3$: one shaded segment.\n\n"
              "**Or**: at least one must be true. $x < -1$ or $x > 4$ shades two separate rays pointing away from each other.")
    L.mc("Which number is a solution of $-2 < x \\le 3$?",
         [("$3$", ""), ("$-2$", "$-2 < x$ doesn't include $-2$."), ("$4$", "$4$ is more than $3$."),
          ("$-3$", "$-3$ is less than $-2$.")],
         0, ["$x$ must be more than $-2$ and at most $3$.", "Which choice fits both?"],
         "$3$ is more than $-2$ and $3 \\le 3$. Both parts hold.")
    L.mc("Solve $1 < x + 3 < 7$.",
         [("$-2 < x < 4$", ""), ("$4 < x < 10$", "Subtract $3$ from all three parts."),
          ("$-2 < x < 7$", "Subtract $3$ from every part, including the $7$."),
          ("$1 < x < 4$", "Subtract $3$ from the $1$ too.")],
         0, ["Do the same thing to all three parts.", "$1 - 3$ and $7 - 3$."],
         "Subtract $3$ from all three parts: $-2 < x < 4$.")
    L.number_line("Solve $-1 \\le x - 2 < 3$ and show it on the line.", "1 <= x < 5", "(x - 2 >= -1) & (x - 2 < 3)", -6, 6,
                  ["Add $2$ to all three parts.", "$1 \\le x < 5$: which end is included?"],
                  "Add $2$ everywhere: $1 \\le x < 5$. Filled dot at $1$, open dot at $5$, shaded between.")
    L.mc("Solve $-4 \\le 2x \\le 10$.",
         [("$-2 \\le x \\le 5$", ""), ("$-8 \\le x \\le 20$", "Divide by $2$, don't multiply."),
          ("$-2 \\ge x \\ge 5$", "Dividing by positive $2$ keeps the signs."),
          ("$-6 \\le x \\le 8$", "$2x$ means times $2$; divide.")],
         0, ["Divide all three parts by $2$.", "$2$ is positive, so the signs stay."],
         "Divide by $2$: $-2 \\le x \\le 5$.")
    L.tf("True or false: $x = 0$ is a solution of \"$x < -1$ or $x > 4$\".", False,
         "$0$ is not less than $-1$ and not more than $4$: neither part holds.",
         "Right: $0$ is between $-1$ and $4$, so neither part is true.",
         ["Check each part.", "For \"or\" you need at least one to be true."],
         "$0 < -1$ is false and $0 > 4$ is false, so $0$ is not a solution.")
    L.mc("**Transfer.** A recipe works if the oven is between $175$ and $200$ degrees, inclusive. Which oven setting $s$ is **not** okay?",
         [("$205$", ""), ("$175$", "Inclusive: $175$ is allowed."), ("$190$", "$190$ is between $175$ and $200$."),
          ("$200$", "Inclusive: $200$ is allowed.")],
         0, ["$175 \\le s \\le 200$.", "Which number is outside?"],
         "$175 \\le s \\le 200$; $205$ is too hot.")
    L.num("**Transfer.** How many whole numbers satisfy $-1 < x < 4$?", 4, "4",
          [(6, "The ends $-1$ and $4$ are not included."), (5, "Count only $0, 1, 2, 3$.")],
          ["List them: start after $-1$, stop before $4$.", "$0, 1, 2, 3$."],
          "$0, 1, 2, 3$: four whole numbers.")
    return L


LESSONS = [inequality_notation, solve_linear_inequalities, compound_inequalities]

if __name__ == "__main__":
    for make in LESSONS:
        lesson = make().to_dict()
        write_json(PIPELINE / "drafts" / f"{lesson['skillId']}.json", lesson)
        print(f"wrote {lesson['skillId']}: {len(lesson['steps'])} steps")
