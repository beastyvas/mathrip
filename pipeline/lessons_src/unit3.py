"""Hand-written lessons for Unit 3 (Linear Equations). Original content.

Run: python pipeline/lessons_src/unit3.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts

Every numeric answer carries `equation` ("lhs - (rhs)"), which verify.py re-solves with SymPy.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402


def eq(lhs: str, rhs: str) -> str:
    return f"({lhs}) - ({rhs})"


def one_step_add_subtract() -> Lesson:
    L = Lesson("one-step-add-subtract", "Keep it balanced",
               "Solve equations like x + a = b by doing the same thing to both sides.")
    L.num("A scale balances. One side has a bag of $x$ grams and a $5$ g weight; the other side has $12$ g. What is $x$?",
          7, "12 - 5",
          [(17, "Adding $5$ again makes the bag heavier than the other side."),
           (5, "$5$ is the weight next to the bag, not the bag.")],
          ["Take the $5$ g weight off both sides.", "$12 - 5 = ?$"],
          "Remove $5$ g from both sides: $x = 12 - 5 = 7$ grams.", equation=eq("x + 5", "12"))
    L.explain("An **equation** is a balance: both sides are equal. Whatever you do to one side, do to the other, and it stays balanced.\n\n"
              "To get $x$ alone, **undo** what is being done to it. Adding is undone by subtracting, and subtracting by adding.")
    L.mc("To solve $x + 9 = 20$, what should you do to both sides?",
         [("Subtract $9$", ""), ("Add $9$", "That gives $x + 18$ on the left: further from $x$ alone."),
          ("Subtract $20$", "The $20$ is on the other side; it isn't attached to $x$."),
          ("Divide by $9$", "$9$ is added to $x$, not multiplied.")],
         0, ["What is being done to $x$?", "$9$ is added, so undo it by subtracting $9$."],
         "$x + 9 = 20$; subtract $9$ from both sides: $x = 11$.")
    L.num("Solve $x + 9 = 20$.", 11, "20 - 9",
          [(29, "Undo adding by subtracting: $20 - 9$."),
           (-11, "Check: $-11 + 9 = -2$, not $20$.")],
          ["Subtract $9$ from both sides.", "$20 - 9 = ?$"],
          "$x = 20 - 9 = 11$. Check: $11 + 9 = 20$.", equation=eq("x + 9", "20"))
    L.num("Solve $x - 4 = 10$.", 14, "10 + 4",
          [(6, "Undo subtracting by **adding** $4$ to both sides."),
           (-14, "Check: $-14 - 4 = -18$.")],
          ["$4$ is subtracted from $x$. Undo it.", "Add $4$: $10 + 4$."],
          "Add $4$ to both sides: $x = 14$. Check: $14 - 4 = 10$.", equation=eq("x - 4", "10"))
    L.num("Solve $x + 7 = 3$.", -4, "3 - 7",
          [(10, "Subtract $7$, don't add it."),
           (4, "$3 - 7$ is negative.")],
          ["Subtract $7$ from both sides.", "$3 - 7 = ?$"],
          "$x = 3 - 7 = -4$. Check: $-4 + 7 = 3$.", equation=eq("x + 7", "3"))
    L.num("Solve $15 = x - 6$.", 21, "15 + 6",
          [(9, "$x$ has $6$ taken away; undo it by adding $6$."),
           (-21, "Check: $-21 - 6 = -27$.")],
          ["$x$ can be on the right; the steps are the same.", "Add $6$ to both sides."],
          "Add $6$: $21 = x$, so $x = 21$.", equation=eq("15", "x - 6"))
    L.tf("True or false: $x = 5$ is a solution of $x - 2 = 7$.", False,
         "Substitute: $5 - 2 = 3$, not $7$.",
         "Right: $5 - 2 = 3 \\ne 7$. The solution is $9$.",
         ["Put $5$ in for $x$.", "Does $5 - 2$ equal $7$?"],
         "Check by substituting: $5 - 2 = 3$, which is not $7$. The solution is $x = 9$.")
    L.num("**Transfer.** After spending $18$ dollars you have $47$ left. Solve $x - 18 = 47$ for how much you started with.",
          65, "47 + 18",
          [(29, "You had *more* before spending. Add the $18$ back."),
           (47, "That's what is left, not what you started with.")],
          ["Add $18$ to both sides.", "$47 + 18 = ?$"],
          "$x = 47 + 18 = 65$ dollars.", equation=eq("x - 18", "47"))
    L.num("**Transfer.** A plant grew $8$ cm and is now $23$ cm tall. Solve $x + 8 = 23$ for its old height.",
          15, "23 - 8",
          [(31, "It was shorter before. Subtract the $8$ cm it grew."),
           (8, "$8$ is how much it grew.")],
          ["Subtract $8$ from both sides.", "$23 - 8 = ?$"],
          "$x = 23 - 8 = 15$ cm.", equation=eq("x + 8", "23"))
    return L


def one_step_multiply_divide() -> Lesson:
    L = Lesson("one-step-multiply-divide", "Undo the multiply",
               "Solve equations like ax = b and x/a = b by dividing or multiplying both sides.")
    L.num("$4$ identical boxes weigh $36$ kg together. How much does one box weigh?", 9, "36/4",
          [(144, "Sharing $36$ kg among $4$ boxes means dividing."),
           (32, "That subtracts $4$. Four boxes share the weight equally.")],
          ["$4x = 36$.", "$36 \\div 4 = ?$"],
          "$4x = 36$, so $x = 36 \\div 4 = 9$ kg.", equation=eq("4*x", "36"))
    L.explain("Multiplying is undone by **dividing**, and dividing is undone by **multiplying**.\n\n"
              "$3x = 15$: divide both sides by $3$ to get $x = 5$.\n\n$\\frac{x}{2} = 6$: multiply both sides by $2$ to get $x = 12$.")
    L.num("Solve $3x = 15$.", 5, "15/3",
          [(12, "$3x$ means $3$ times $x$. Undo it by dividing, not subtracting."),
           (45, "Divide by $3$, don't multiply.")],
          ["Divide both sides by $3$.", "$15 \\div 3 = ?$"],
          "$x = 15 \\div 3 = 5$. Check: $3 \\times 5 = 15$.", equation=eq("3*x", "15"))
    L.num("Solve $\\frac{x}{2} = 6$.", 12, "6*2",
          [(3, "$x$ is divided by $2$. Undo it by **multiplying** by $2$."),
           (8, "Multiply, don't add.")],
          ["Multiply both sides by $2$.", "$6 \\times 2 = ?$"],
          "$x = 6 \\times 2 = 12$. Check: $12 \\div 2 = 6$.", equation=eq("x/2", "6"))
    L.num("Solve $-5x = 30$.", -6, "30/(-5)",
          [(6, "Divide by $-5$, including its sign: a positive divided by a negative is negative."),
           (35, "$-5x$ is multiplication. Divide both sides by $-5$.")],
          ["Divide both sides by $-5$.", "$30 \\div (-5) = ?$"],
          "$x = 30 \\div (-5) = -6$. Check: $-5 \\times (-6) = 30$.", equation=eq("-5*x", "30"))
    L.num("Solve $\\frac{x}{-3} = 4$.", -12, "4*(-3)",
          [(12, "Multiply by $-3$, including its sign."),
           ("-4/3", "Undo dividing by multiplying, not dividing again.")],
          ["Multiply both sides by $-3$.", "$4 \\times (-3) = ?$"],
          "$x = 4 \\times (-3) = -12$.", equation=eq("x/(-3)", "4"))
    L.mc("To solve $\\frac{2}{3}x = 10$, which single step gets $x$ alone?",
         [("Multiply both sides by $\\frac{3}{2}$", ""),
          ("Multiply both sides by $\\frac{2}{3}$", "That makes it $\\frac{4}{9}x$. Use the reciprocal."),
          ("Subtract $\\frac{2}{3}$", "$\\frac{2}{3}$ multiplies $x$; subtracting won't undo it."),
          ("Divide both sides by $3$", "That only undoes part of it.")],
         0, ["What number times $\\frac{2}{3}$ gives $1$?", "The reciprocal of $\\frac{2}{3}$ is $\\frac{3}{2}$."],
         "$\\frac{3}{2} \\cdot \\frac{2}{3}x = x$, and $\\frac{3}{2} \\cdot 10 = 15$. So $x = 15$.")
    L.num("Solve $\\frac{2}{3}x = 10$.", 15, "10*Rational(3,2)",
          [("20/3", "Multiply by $\\frac{3}{2}$, not $\\frac{2}{3}$."),
           (5, "Dividing by $2$ alone isn't enough; then multiply by $3$.")],
          ["Multiply both sides by $\\frac{3}{2}$.", "$10 \\times \\frac{3}{2} = 15$."],
          "$x = 10 \\cdot \\frac{3}{2} = 15$. Check: $\\frac{2}{3} \\times 15 = 10$.", equation=eq("Rational(2,3)*x", "10"))
    L.num("**Transfer.** A car travels $240$ km in $3$ hours at a steady speed. Solve $3s = 240$ for the speed in km/h.",
          80, "240/3", [(720, "Speed is distance divided by time."), (237, "Divide, don't subtract.")],
          ["Divide both sides by $3$.", "$240 \\div 3 = ?$"],
          "$s = 240 \\div 3 = 80$ km/h.", equation=eq("3*x", "240"))
    L.num("**Transfer.** A bill split evenly $5$ ways comes to $14$ dollars each. Solve $\\frac{b}{5} = 14$ for the total bill.",
          70, "14*5", [("14/5", "Each share is the total divided by $5$, so multiply back."), (19, "Multiply by $5$, don't add.")],
          ["Multiply both sides by $5$.", "$14 \\times 5 = ?$"],
          "$b = 14 \\times 5 = 70$ dollars.", equation=eq("x/5", "14"))
    return L


def two_step_equations() -> Lesson:
    L = Lesson("two-step-equations", "Two moves to x",
               "Solve equations like ax + b = c: undo the adding first, then the multiplying.")
    L.num("A taxi charges $3$ dollars plus $2$ dollars per km. A ride cost $19$ dollars. How many km was it?",
          8, "(19 - 3)/2",
          [(11, "Take off the $3$ first, then divide by $2$: $(19 - 3) \\div 2$."),
           ("19/2", "Remove the $3$ dollar start fee before dividing.")],
          ["Remove the $3$ start fee: $16$ dollars of distance.", "$16 \\div 2 = ?$"],
          "$2x + 3 = 19$: subtract $3$ to get $2x = 16$, divide by $2$: $x = 8$ km.", equation=eq("2*x + 3", "19"))
    L.explain("For $2x + 3 = 19$, undo things in **reverse order**. The $x$ was multiplied by $2$, then $3$ was added. So:\n\n"
              "1. Subtract $3$: $2x = 16$\n2. Divide by $2$: $x = 8$\n\nLike taking off shoes before socks.")
    L.order("Put the steps for solving $4x - 5 = 23$ in order.",
            ["$4x - 5 = 23$", "$4x = 28$", "$x = 7$"], [1, 2, 0],
            ["Undo the $-5$ first.", "Add $5$, then divide by $4$."],
            "Add $5$: $4x = 28$. Divide by $4$: $x = 7$.")
    L.num("Solve $4x - 5 = 23$.", 7, "(23 + 5)/4",
          [("9/2", "Add the $5$, don't subtract it: $4x = 28$."),
           (28, "That's $4x$. Divide by $4$ to get $x$.")],
          ["Add $5$ to both sides.", "$28 \\div 4 = ?$"],
          "$4x = 28$, so $x = 7$. Check: $4(7) - 5 = 23$.", equation=eq("4*x - 5", "23"))
    L.num("Solve $3x + 8 = 2$.", -2, "(2 - 8)/3",
          [("10/3", "Subtract $8$: $3x = 2 - 8 = -6$."),
           (2, "Watch the sign: $2 - 8 = -6$, and $-6 \\div 3$ is negative.")],
          ["Subtract $8$ from both sides.", "$3x = -6$. Divide by $3$."],
          "$3x = -6$, so $x = -2$. Check: $3(-2) + 8 = 2$.", equation=eq("3*x + 8", "2"))
    L.num("Solve $\\frac{x}{2} + 1 = 6$.", 10, "(6 - 1)*2",
          [(14, "Undo the $+1$ first: $\\frac{x}{2} = 5$, then multiply by $2$."),
           ("5/2", "Multiply by $2$ to undo dividing.")],
          ["Subtract $1$: $\\frac{x}{2} = 5$.", "Multiply by $2$."],
          "$\\frac{x}{2} = 5$, so $x = 10$.", equation=eq("x/2 + 1", "6"))
    L.num("Solve $10 - 2x = 4$.", 3, "(4 - 10)/(-2)",
          [(-3, "Dividing $-6$ by $-2$ gives a positive."),
           (7, "Subtract $10$ first: $-2x = -6$.")],
          ["Subtract $10$ from both sides: $-2x = -6$.", "Divide by $-2$."],
          "$-2x = -6$, so $x = 3$. Check: $10 - 2(3) = 4$.", equation=eq("10 - 2*x", "4"))
    L.num("**Transfer.** A phone plan is $15$ dollars a month plus $5$ dollars per GB. One month cost $40$ dollars. How many GB were used?",
          5, "(40 - 15)/5",
          [(11, "Remove the $15$ first: $(40 - 15) \\div 5$."), (25, "That's the data cost. Divide by $5$ per GB.")],
          ["$5g + 15 = 40$.", "$5g = 25$."],
          "$5g + 15 = 40 \\Rightarrow 5g = 25 \\Rightarrow g = 5$ GB.", equation=eq("5*x + 15", "40"))
    L.num("**Transfer.** You have $50$ dollars and save $12$ dollars a week. After how many weeks will you have $110$ dollars?",
          5, "(110 - 50)/12",
          [(60, "That's the amount to save. Divide by $12$ a week."), ("55/6", "Subtract the $50$ you already have first.")],
          ["$12w + 50 = 110$.", "$12w = 60$."],
          "$12w = 60$, so $w = 5$ weeks.", equation=eq("12*x + 50", "110"))
    return L


def multi_step_equations() -> Lesson:
    L = Lesson("multi-step-equations", "Tidy, then solve",
               "Solve equations with brackets or like terms by simplifying each side first.")
    L.num("Solve $2(x + 3) = 14$.", 4, "14/2 - 3",
          [(8, "The $2$ multiplies the $3$ too: $2x + 6 = 14$."),
           (5.5, "Distribute fully: $2x + 6$, not $2x + 3$.")],
          ["Distribute: $2x + 6 = 14$.", "Subtract $6$, then divide by $2$."],
          "$2x + 6 = 14 \\Rightarrow 2x = 8 \\Rightarrow x = 4$.", equation=eq("2*(x + 3)", "14"))
    L.explain("When an equation looks messy, **tidy each side first**:\n\n1. Distribute to clear brackets.\n2. Combine like terms.\n3. Solve the two-step equation that's left.")
    L.num("Solve $3x + 2x - 4 = 21$.", 5, "(21 + 4)/5",
          [("17/5", "Add the $4$, don't subtract it: $5x = 25$."),
           (25, "That's $5x$. Divide by $5$.")],
          ["Combine: $5x - 4 = 21$.", "$5x = 25$."],
          "$5x - 4 = 21 \\Rightarrow 5x = 25 \\Rightarrow x = 5$.", equation=eq("3*x + 2*x - 4", "21"))
    L.order("Put the steps for solving $3(x - 2) + x = 10$ in order.",
            ["$3(x - 2) + x = 10$", "$3x - 6 + x = 10$", "$4x - 6 = 10$", "$4x = 16$", "$x = 4$"], [2, 0, 4, 1, 3],
            ["Distribute first.", "Then combine like terms, then solve."],
            "Distribute, combine $3x + x = 4x$, add $6$, divide by $4$.")
    L.num("Solve $3(x - 2) + x = 10$.", 4, "(10 + 6)/4",
          [(3, "$3(x - 2) = 3x - 6$, so add $6$: $4x = 16$."), (16, "That's $4x$. Divide by $4$.")],
          ["$3x - 6 + x = 10$.", "$4x - 6 = 10$."],
          "$4x - 6 = 10 \\Rightarrow 4x = 16 \\Rightarrow x = 4$.", equation=eq("3*(x - 2) + x", "10"))
    L.num("Solve $5 - 2(x + 1) = -7$.", 5, "5",
          [(-5, "$-2(x + 1) = -2x - 2$. Then $3 - 2x = -7$, so $-2x = -10$."),
           (7, "Distribute the $-2$ to both terms: $-2x - 2$.")],
          ["Distribute: $5 - 2x - 2 = -7$.", "$3 - 2x = -7$, so $-2x = -10$."],
          "$3 - 2x = -7 \\Rightarrow -2x = -10 \\Rightarrow x = 5$.", equation=eq("5 - 2*(x + 1)", "-7"))
    L.num("**Transfer.** Three friends each pay for a $x$ dollar ticket plus a $4$ dollar snack, $36$ dollars in total. Solve $3(x + 4) = 36$.",
          8, "36/3 - 4", [(32, "Divide by $3$ first or distribute: $3x + 12 = 36$."), (12, "$36 \\div 3 = 12$ is the ticket plus snack.")],
          ["$3x + 12 = 36$.", "$3x = 24$."],
          "$3x + 12 = 36 \\Rightarrow 3x = 24 \\Rightarrow x = 8$ dollars.", equation=eq("3*(x + 4)", "36"))
    L.num("**Transfer.** A rectangle's perimeter is $2(x + 2x) = 42$ cm. What is $x$?",
          7, "42/6", [(14, "$x + 2x = 3x$, so $6x = 42$."), (21, "That's half the perimeter. Then $3x = 21$.")],
          ["$2(3x) = 42$.", "$6x = 42$."],
          "$2(3x) = 6x = 42$, so $x = 7$ cm.", equation=eq("2*(x + 2*x)", "42"))
    return L


def variables_both_sides() -> Lesson:
    L = Lesson("variables-both-sides", "Gather the x's",
               "Solve equations with the variable on both sides by moving all variable terms to one side.")
    L.num("Gym A costs $20 + 5m$ dollars for $m$ months; Gym B costs $9m$. After how many months do they cost the same? Solve $20 + 5m = 9m$.",
          5, "20/(9 - 5)",
          [(20, "That's $4m$. Divide by $4$."), ("10/7", "Subtract $5m$ from both sides, don't add it: $20 = 4m$.")],
          ["Subtract $5m$ from both sides.", "$20 = 4m$."],
          "$20 = 4m$, so $m = 5$ months. Both cost $45$ dollars then.", equation=eq("20 + 5*x", "9*x"))
    L.explain("With $x$ on both sides, **collect** the $x$ terms on one side and the numbers on the other.\n\n"
              "$5x + 3 = 2x + 12$\n\nSubtract $2x$: $3x + 3 = 12$. Now it's a two-step equation: $x = 3$.")
    L.num("Solve $5x + 3 = 2x + 12$.", 3, "(12 - 3)/(5 - 2)",
          [("9/7", "Subtract $2x$ from both sides, don't add it: $3x + 3 = 12$."),
           (9, "That's $3x$. Divide by $3$.")],
          ["Subtract $2x$: $3x + 3 = 12$.", "$3x = 9$."],
          "$3x + 3 = 12 \\Rightarrow 3x = 9 \\Rightarrow x = 3$.", equation=eq("5*x + 3", "2*x + 12"))
    L.num("Solve $7x - 4 = 3x + 8$.", 3, "(8 + 4)/(7 - 3)",
          [(1, "Add $4$, not subtract: $4x = 12$."), ("6/5", "Subtract $3x$, don't add it.")],
          ["Subtract $3x$: $4x - 4 = 8$.", "$4x = 12$."],
          "$4x - 4 = 8 \\Rightarrow 4x = 12 \\Rightarrow x = 3$.", equation=eq("7*x - 4", "3*x + 8"))
    L.num("Solve $2x + 9 = 5x$.", 3, "9/3",
          [(-3, "Subtract $2x$: $9 = 3x$, which is positive."), ("9/7", "Subtract $2x$, don't add it.")],
          ["Subtract $2x$ from both sides.", "$9 = 3x$."],
          "$9 = 3x$, so $x = 3$.", equation=eq("2*x + 9", "5*x"))
    L.num("Solve $4(x - 1) = 2x + 6$.", 5, "(6 + 4)/2",
          [("7/2", "Distribute fully: $4x - 4$."), (10, "That's $2x$. Divide by $2$.")],
          ["Distribute: $4x - 4 = 2x + 6$.", "$2x = 10$."],
          "$4x - 4 = 2x + 6 \\Rightarrow 2x = 10 \\Rightarrow x = 5$.", equation=eq("4*(x - 1)", "2*x + 6"))
    L.mc("What happens when you solve $3x + 5 = 3x + 2$?",
         [("No solution: it simplifies to $5 = 2$", ""),
          ("$x = 0$", "Try $x = 0$: $5 = 2$ is false."),
          ("Every $x$ works", "That happens when both sides are identical, but here $5 \\ne 2$."),
          ("$x = 1$", "Check: $8 \\ne 5$.")],
         0, ["Subtract $3x$ from both sides.", "What's left: is it ever true?"],
         "Subtracting $3x$ leaves $5 = 2$, which is never true. There is **no solution**.")
    L.num("**Transfer.** Ana has $30$ dollars and saves $5$ a week. Ben has $10$ dollars and saves $9$ a week. After how many weeks do they have the same? Solve $30 + 5w = 10 + 9w$.",
          5, "(30 - 10)/(9 - 5)",
          [(20, "That's $4w$. Divide by $4$."), ("10/7", "Subtract $5w$ from both sides, don't add it.")],
          ["Subtract $5w$: $30 = 10 + 4w$.", "$20 = 4w$."],
          "$30 = 10 + 4w \\Rightarrow 20 = 4w \\Rightarrow w = 5$ weeks.", equation=eq("30 + 5*x", "10 + 9*x"))
    return L


def literal_equations() -> Lesson:
    L = Lesson("literal-equations", "Solve for any letter",
               "Rearrange a formula to make a different variable the subject.")
    L.num("Area is $A = \\ell w$. A rectangle has area $24$ and length $6$. What is its width?", 4, "24/6",
          [(18, "Area is length *times* width, so divide."), (144, "Divide the area by the length.")],
          ["$24 = 6w$.", "$w = 24 \\div 6$."],
          "$24 = 6w$, so $w = 4$.", equation=eq("6*x", "24"))
    L.explain("You can solve a formula **for any letter** with the same moves as before: treat the other letters like numbers and undo what's done to the one you want.\n\n"
              "$A = \\ell w$, solved for $w$: divide both sides by $\\ell$ to get $w = \\frac{A}{\\ell}$.")
    L.mc("Solve $d = rt$ for $t$.",
         [("$t = \\frac{d}{r}$", ""), ("$t = dr$", "$t$ is multiplied by $r$; undo it by dividing."),
          ("$t = \\frac{r}{d}$", "Divide $d$ by $r$, not the other way round."),
          ("$t = d - r$", "$r$ multiplies $t$; it isn't added.")],
         0, ["What is being done to $t$?", "Divide both sides by $r$."],
         "$d = rt$; divide both sides by $r$: $t = \\frac{d}{r}$.")
    L.expr("Solve $y = x + 7$ for $x$.", "y - 7", "y - 7",
           [("y + 7", "$7$ is added to $x$; subtract it from both sides."),
            ("7 - y", "Subtract $7$ from $y$, not $y$ from $7$.")],
           ["Subtract $7$ from both sides.", "$x = y - 7$."],
           "$y - 7 = x$, so $x = y - 7$.")
    L.expr("Solve $y = 3x$ for $x$.", "y/3", "y/3",
           [("3*y", "Undo multiplying by dividing."), ("y - 3", "$3$ multiplies $x$; divide by it.")],
           ["Divide both sides by $3$.", "$x = \\frac{y}{3}$."],
           "$x = \\frac{y}{3}$.")
    L.expr("Solve $y = 2x + 6$ for $x$.", "(y - 6)/2", "(y - 6)/2",
           [("y/2 - 6", "Subtract $6$ first, then divide everything by $2$."),
            ("(y + 6)/2", "Subtract the $6$, don't add it.")],
           ["Subtract $6$: $y - 6 = 2x$.", "Divide by $2$."],
           "$y - 6 = 2x$, so $x = \\frac{y - 6}{2}$.")
    L.num("**Transfer.** The perimeter of a square is $P = 4s$. If $P = 52$ cm, how long is each side?",
          13, "52/4", [(208, "Divide the perimeter by $4$."), (48, "$4$ multiplies $s$; divide by it.")],
          ["$52 = 4s$.", "$s = 52 \\div 4$."],
          "$s = \\frac{P}{4} = 13$ cm.", equation=eq("4*x", "52"))
    L.expr("**Transfer.** Temperature: $y = \\frac{9}{5}x + 32$ turns Celsius $x$ into Fahrenheit $y$. Solve for $x$ to go the other way.",
           "5*(y - 32)/9", "Rational(5,9)*(y - 32)",
           [("9*(y - 32)/5", "Multiply by the reciprocal $\\frac{5}{9}$, not $\\frac{9}{5}$."),
            ("5*y/9 - 32", "Subtract $32$ first, then multiply everything by $\\frac{5}{9}$.")],
           ["Subtract $32$: $y - 32 = \\frac{9}{5}x$.", "Multiply both sides by $\\frac{5}{9}$."],
           "$y - 32 = \\frac{9}{5}x$, so $x = \\frac{5}{9}(y - 32)$.")
    return L


LESSONS = [one_step_add_subtract, one_step_multiply_divide, two_step_equations, multi_step_equations,
           variables_both_sides, literal_equations]

if __name__ == "__main__":
    for make in LESSONS:
        lesson = make().to_dict()
        write_json(PIPELINE / "drafts" / f"{lesson['skillId']}.json", lesson)
        print(f"wrote {lesson['skillId']}: {len(lesson['steps'])} steps")
