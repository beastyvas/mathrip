"""Hand-written lessons for Unit 2 (Expressions). Original content.

Run: python pipeline/lessons_src/unit2.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402


def variables_expressions() -> Lesson:
    L = Lesson("variables-expressions", "Letters that hold numbers",
               "Read and write expressions where a letter stands for an unknown number.")
    L.num("A box holds some marbles. You add $4$ more and now there are $11$. How many were in the box?",
          7, "11 - 4",
          [(15, "That adds $4$ again. The $11$ already includes the $4$ you added."),
           (4, "$4$ is what you added, not what was there.")],
          ["What number plus $4$ makes $11$?", "$? + 4 = 11$."],
          "The box had $11 - 4 = 7$ marbles.")
    L.explain("A **variable** is a letter that stands for a number we don't know yet, or one that can change.\n\n"
              "If the box holds $x$ marbles, then after adding $4$ it holds $x + 4$. That is an **expression**.")
    L.mc("Sam has $x$ dollars and spends $6$. Which expression shows what is left?",
         [("$x - 6$", ""), ("$6 - x$", "That takes $x$ away from $6$. Sam starts with $x$ and $6$ leaves."),
          ("$x + 6$", "Spending makes the amount smaller."),
          ("$6x$", "$6x$ means $6$ times $x$.")],
         0, ["Start with what Sam has: $x$.", "Spending $6$ takes $6$ away."],
         "Start with $x$, take away $6$: $x - 6$.")
    L.explain("Writing a number right next to a letter means **multiply**: $3x$ means $3 \\times x$.\n\n"
              "So if one ticket costs $x$ dollars, $3$ tickets cost $3x$ dollars.")
    L.mc("Which expression means \"$5$ more than twice a number $n$\"?",
         [("$2n + 5$", ""), ("$5n + 2$", "Twice means times $2$, so the $2$ multiplies $n$."),
          ("$2(n + 5)$", "That doubles $n + 5$. Here only $n$ is doubled, then $5$ is added."),
          ("$2 + 5n$", "Twice a number is $2n$, not $5n$.")],
         0, ["\"Twice a number\" is $2n$.", "\"$5$ more than\" that means add $5$."],
         "Twice $n$ is $2n$; $5$ more is $2n + 5$.")
    L.tf("True or false: $x + x + x$ is the same as $3x$.", True,
         "Right: three copies of $x$ is $3$ times $x$.",
         "Try $x = 2$: $2 + 2 + 2 = 6$ and $3 \\times 2 = 6$.",
         ["Pick a number for $x$ and test both.", "Adding $x$ three times is the same as multiplying it by $3$."],
         "Adding $x$ three times is $3 \\times x = 3x$, for every $x$.")
    L.expr("A pizza is cut into $8$ slices and $x$ slices are eaten. Write an expression for the slices left.",
           "8 - x", "8 - x",
           [("x - 8", "That would be negative for a few eaten slices. Start from the $8$."),
            ("8*x", "Eating takes slices away; it doesn't multiply.")],
           ["Start with all $8$ slices.", "Take away the $x$ that were eaten."],
           "Start with $8$ and take away $x$: $8 - x$.")
    L.expr("A ride costs $3$ dollars to get in plus $2$ dollars per ride. Write the cost of $x$ rides.",
           "2*x + 3", "2*x + 3",
           [("3*x + 2", "The $3$ is paid once. The $2$ is paid for every ride, so it multiplies $x$."),
            ("5*x", "Only the $2$ dollars repeats with each ride; the $3$ is paid once.")],
           ["Each ride costs $2$, so $x$ rides cost $2x$.", "Add the one-time $3$."],
           "Rides cost $2x$, plus the entry $3$: $2x + 3$.")
    L.num("**Transfer.** A gym charges $20$ dollars to join plus $15$ dollars a month. Using $20 + 15m$, what is the cost for $m = 4$ months?",
          80, "20 + 15*4",
          [(140, "Multiply first: $15 \\times 4 = 60$, then add $20$."),
           (35, "$15m$ means $15$ times the number of months.")],
          ["Replace $m$ with $4$.", "$15 \\times 4 = 60$; then add $20$."],
          "$20 + 15 \\times 4 = 20 + 60 = 80$ dollars.")
    L.mc("**Transfer.** A phone plan costs $c$ dollars a month. Which expression gives the cost for a year?",
         [("$12c$", ""), ("$c + 12$", "That adds $12$ dollars once instead of paying $c$ twelve times."),
          ("$\\frac{c}{12}$", "That splits one month's cost into $12$ parts."),
          ("$c^{12}$", "Twelve months means twelve copies of $c$ added, which is $12c$.")],
         0, ["How many months are in a year?", "Paying $c$ twelve times is $12 \\times c$."],
         "Twelve months at $c$ each: $12c$.")
    return L


def evaluate_expressions() -> Lesson:
    L = Lesson("evaluate-expressions", "Plug it in",
               "Evaluate an expression by replacing each variable with its value, then following order of operations.")
    L.num("If $x = 5$, what is $x + 9$?", 14, "5 + 9",
          [(59, "Replace $x$ with $5$ and add, don't write the digits side by side."),
           (4, "That is $9 - 5$. The expression adds.")],
          ["Swap $x$ for $5$.", "$5 + 9 = ?$"],
          "$x + 9$ becomes $5 + 9 = 14$.")
    L.explain("To **evaluate** an expression, replace each variable with its value, in brackets, then work it out with the order of operations.\n\n"
              "For $3x$ with $x = 4$: $3(4) = 12$, not $34$.")
    L.num("If $x = 4$, what is $3x$?", 12, "3*4",
          [(34, "$3x$ means $3$ times $x$, so $3 \\times 4$."),
           (7, "$3x$ is multiplication, not addition.")],
          ["Write it as $3(4)$.", "$3 \\times 4 = ?$"],
          "$3x = 3(4) = 12$.")
    L.num("If $n = 6$, what is $2n - 5$?", 7, "2*6 - 5",
          [(-4, "Multiply first: $2 \\times 6 = 12$, then subtract $5$."),
           (17, "The expression subtracts $5$: $12 - 5$, not $12 + 5$.")],
          ["$2n = 2(6)$.", "$12 - 5 = ?$"],
          "$2(6) - 5 = 12 - 5 = 7$.")
    L.num("If $x = -3$, what is $x^2$?", 9, "(-3)**2",
          [(-9, "Square the whole $-3$: $(-3)(-3)$. Two negatives make a positive."),
           (-6, "Squaring is multiplying by itself, not by $2$.")],
          ["Put $-3$ in brackets: $(-3)^2$.", "$(-3) \\times (-3) = ?$"],
          "$(-3)^2 = (-3)(-3) = 9$. Brackets keep the negative sign with the number.")
    L.num("If $a = 2$ and $b = -5$, what is $4a + b$?", 3, "4*2 + (-5)",
          [(13, "$b$ is $-5$, so you add a negative: $8 + (-5)$."),
           (-3, "$4a = 4 \\times 2 = 8$. Then $8 + (-5)$.")],
          ["$4a = 4(2) = 8$.", "$8 + (-5) = ?$"],
          "$4(2) + (-5) = 8 - 5 = 3$.")
    L.num("If $x = 3$, what is $2(x + 4)$?", 14, "2*(3 + 4)",
          [(10, "The $2$ multiplies the whole bracket: $2 \\times 7$, not $2 \\times 3 + 4$."),
           (11, "The $2$ multiplies the $x$ too: $2 \\times (3 + 4)$, not $3 + 2 \\times 4$.")],
          ["Brackets first: $x + 4 = 7$.", "$2 \\times 7 = ?$"],
          "$2(3 + 4) = 2(7) = 14$.")
    L.num("If $y = 4$, what is $\\frac{y + 8}{3}$?", 4, "(4 + 8)/3",
          [(6.67, "The fraction bar groups the top: add first, $4 + 8 = 12$, then divide the whole thing by $3$."),
           (12, "Don't forget to divide by $3$.")],
          ["The top is $4 + 8$.", "$12 \\div 3 = ?$"],
          "$\\frac{4 + 8}{3} = \\frac{12}{3} = 4$.")
    L.num("**Transfer.** The temperature in Fahrenheit is $1.8C + 32$. What is it when $C = 25$?",
          77, "Rational(18,10)*25 + 32",
          [(45, "That is $1.8 \\times 25$ alone. Add the $32$."),
           (102.6, "Multiply first: $1.8 \\times 25 = 45$, then add $32$.")],
          ["$1.8 \\times 25 = 45$.", "$45 + 32 = ?$"],
          "$1.8(25) + 32 = 45 + 32 = 77$ degrees.")
    L.num("**Transfer.** A ball dropped from a height falls $5t^2$ metres in $t$ seconds. How far does it fall in $3$ seconds?",
          45, "5*3**2",
          [(225, "Square only the $t$: $3^2 = 9$, then times $5$."),
           (30, "$t^2$ means $3 \\times 3$, not $3 \\times 2$.")],
          ["$t^2 = 3^2 = 9$.", "$5 \\times 9 = ?$"],
          "$5(3)^2 = 5 \\times 9 = 45$ metres.")
    return L


def combine_like_terms() -> Lesson:
    L = Lesson("combine-like-terms", "Like with like",
               "Simplify expressions by adding and subtracting terms that have the same variable part.")
    L.num("You have $3$ apples, then get $5$ apples and $2$ pears. How many apples do you have?",
          8, "3 + 5",
          [(10, "Pears aren't apples. Count only the apples."),
           (5, "You had $3$ apples already.")],
          ["Apples: $3$ and $5$.", "Leave the pears out."],
          "$3 + 5 = 8$ apples. The pears stay separate.")
    L.explain("**Like terms** have exactly the same variable part: $3x$ and $5x$ are like terms; $3x$ and $2y$ are not, and neither are $x$ and $x^2$.\n\n"
              "Combine like terms by adding their numbers (**coefficients**): $3x + 5x = 8x$.")
    L.mc("Which pair are like terms?",
         [("$4x$ and $-7x$", ""), ("$4x$ and $4y$", "Same number, but different letters: not like terms."),
          ("$x$ and $x^2$", "The powers differ, so these are different kinds of terms."),
          ("$3$ and $3x$", "One has $x$ and one doesn't.")],
         0, ["Look only at the letters and powers.", "The numbers in front can be different."],
         "$4x$ and $-7x$ both have exactly $x$, so they are like terms.")
    L.expr("Simplify $3x + 5x$.", "8*x", "8*x",
           [("8*x**2", "Adding $x$'s doesn't change them into $x^2$: three $x$ plus five $x$ is eight $x$."),
            ("15*x", "Add the coefficients, don't multiply them.")],
           ["How many $x$'s altogether?", "$3 + 5 = 8$."],
           "$3x + 5x = (3 + 5)x = 8x$.", form="simplified")
    L.expr("Simplify $7y - 2y$.", "5*y", "5*y",
           [("5", "The $y$ stays: seven $y$ take away two $y$ leaves five $y$."),
            ("9*y", "It's subtraction: $7 - 2$.")],
           ["$7 - 2 = ?$", "Keep the $y$."],
           "$7y - 2y = 5y$.", form="simplified")
    L.expr("Simplify $4x + 3 + 2x + 6$.", "6*x + 9", "6*x + 9",
           [("15*x", "$3$ and $6$ have no $x$, so they can't join the $x$ terms."),
            ("6*x + 3", "Add the plain numbers too: $3 + 6$.")],
           ["Group the $x$ terms: $4x + 2x$.", "Group the numbers: $3 + 6$."],
           "$x$ terms: $4x + 2x = 6x$. Numbers: $3 + 6 = 9$. Result: $6x + 9$.", form="simplified")
    L.expr("Simplify $5x - 8 - 3x + 2$.", "2*x - 6", "2*x - 6",
           [("2*x - 10", "The $+2$ goes with the $-8$: $-8 + 2 = -6$."),
            ("8*x - 6", "The $3x$ is subtracted: $5x - 3x$.")],
           ["Each term keeps the sign in front of it.", "$5x - 3x = 2x$ and $-8 + 2 = -6$."],
           "$5x - 3x = 2x$, and $-8 + 2 = -6$. Result: $2x - 6$.", form="simplified")
    L.match("Match each expression to its simplified form.",
            [("$3x + 2x$", "$5x$"), ("$4x - x + 2$", "$3x + 2$"), ("$2x + 3 + x$", "$3x + 3$"), ("$7x - 2x - x$", "$4x$")],
            [2, 0, 3, 1],
            ["Add or subtract the $x$ terms; plain numbers stay separate.", "$4x - x = 3x$, and $7 - 2 - 1 = 4$."],
            "$3x + 2x = 5x$, $4x - x + 2 = 3x + 2$, $2x + 3 + x = 3x + 3$, $7x - 2x - x = 4x$.")
    L.tf("True or false: $2x + 3y$ simplifies to $5xy$.", False,
         "They are not like terms, so they can't be combined.",
         "Right: different letters stay apart.",
         ["Are $2x$ and $3y$ like terms?", "Try $x = 1, y = 1$: $2 + 3 = 5$, but try $x = 2, y = 1$."],
         "$2x$ and $3y$ have different variables, so $2x + 3y$ is already as simple as it gets.")
    L.expr("**Transfer.** A rectangle has sides $x$, $2x$, $x$ and $2x$. Write its perimeter, simplified.",
           "6*x", "x + 2*x + x + 2*x",
           [("3*x", "That is only two sides. Add all four."),
            ("4*x**2", "Perimeter adds the sides; nothing is multiplied together.")],
           ["Add all four sides.", "$1 + 2 + 1 + 2 = 6$."],
           "$x + 2x + x + 2x = 6x$.", form="simplified")
    L.expr("**Transfer.** You buy $3$ notebooks at $n$ dollars and $2$ more notebooks at $n$ dollars, plus a $4$ dollar pen. Write the total, simplified.",
           "5*n + 4", "3*n + 2*n + 4",
           [("9*n", "The pen isn't a notebook, so its $4$ stays separate."),
            ("6*n", "$3 + 2 = 5$ notebooks; then add the pen.")],
           ["Notebooks: $3n + 2n$.", "Then add $4$ for the pen."],
           "$3n + 2n + 4 = 5n + 4$ dollars.", form="simplified")
    return L


def distributive_property() -> Lesson:
    L = Lesson("distributive-property", "Share the multiply",
               "Use the distributive property to multiply a number into a bracket.")
    L.num("Three friends each buy a $2$ dollar drink and a $5$ dollar sandwich. What is the total?",
          21, "3*(2 + 5)",
          [(11, "Each of the $3$ friends pays $2 + 5$. Multiply by $3$."),
           (15, "Don't forget the drinks: each friend pays $2 + 5 = 7$.")],
          ["One friend pays $2 + 5 = 7$.", "Three friends: $3 \\times 7$."],
          "$3 \\times (2 + 5) = 3 \\times 7 = 21$. Also $3 \\times 2 + 3 \\times 5 = 6 + 15 = 21$.")
    L.explain("That's the **distributive property**: multiplying a sum is the same as multiplying each part.\n\n"
              "$$a(b + c) = ab + ac$$\n\nThe number outside reaches **every** term inside.")
    L.mc("Which is equal to $4(x + 3)$?",
         [("$4x + 12$", ""), ("$4x + 3$", "The $4$ must multiply the $3$ too."),
          ("$x + 12$", "The $4$ must multiply the $x$ too."),
          ("$4x + 7$", "$4 \\times 3 = 12$, not $4 + 3$.")],
         0, ["Multiply $4$ by $x$, then $4$ by $3$.", "$4 \\times 3 = 12$."],
         "$4(x + 3) = 4 \\cdot x + 4 \\cdot 3 = 4x + 12$.")
    L.expr("Expand $5(x + 2)$.", "5*x + 10", "5*(x + 2)",
           [("5*x + 2", "The $5$ multiplies the $2$ as well."),
            ("5*x + 7", "Multiply $5 \\times 2$, don't add.")],
           ["$5 \\times x = 5x$.", "$5 \\times 2 = 10$."],
           "$5(x + 2) = 5x + 10$.", form="expanded")
    L.expr("Expand $3(2x - 4)$.", "6*x - 12", "3*(2*x - 4)",
           [("6*x - 4", "The $3$ multiplies the $-4$ too."),
            ("5*x - 12", "$3 \\times 2x = 6x$: multiply the coefficient.")],
           ["$3 \\times 2x = 6x$.", "$3 \\times (-4) = -12$."],
           "$3(2x - 4) = 6x - 12$.", form="expanded")
    L.blanks("Fill in the blanks: tap a tile, it drops into the next empty slot.",
             "$3(x + 4) =$ [] $x \\, +$ []", ["$3$", "$4$", "$12$", "$7$"], [0, 2],
             ["The $3$ multiplies the $x$: $3 \\cdot x$.", "The $3$ also multiplies the $4$."],
             "$3(x + 4) = 3x + 3 \\cdot 4 = 3x + 12$.")
    L.explain("A negative outside flips the sign of **every** term inside:\n\n$$-2(x - 5) = -2x + 10$$\n\n"
              "because $-2 \\times (-5) = +10$.")
    L.expr("Expand $-2(x - 5)$.", "-2*x + 10", "-2*(x - 5)",
           [("-2*x - 10", "$-2 \\times (-5)$ is positive: two negatives make a positive."),
            ("-2*x - 5", "The $-2$ multiplies the $-5$ too.")],
           ["$-2 \\times x = -2x$.", "$-2 \\times (-5) = ?$"],
           "$-2(x - 5) = -2x + 10$.", form="expanded")
    L.blanks("Fill in the blanks.",
             "$-4(x - 3) =$ [] $x \\, +$ []", ["$-4$", "$4$", "$12$", "$-12$", "$-3$"], [0, 2],
             ["$-4 \\cdot x = -4x$.", "$-4 \\cdot (-3)$: two negatives make a positive."],
             "$-4(x - 3) = -4x + 12$.")
    L.expr("Expand $-(x + 7)$.", "-x - 7", "-(x + 7)",
           [("-x + 7", "The minus sign reaches the $7$ as well."),
            ("x - 7", "The minus sign reaches the $x$ as well.")],
           ["$-(x + 7)$ means $-1 \\times (x + 7)$.", "Flip the sign of both terms."],
           "$-(x + 7) = -x - 7$.", form="expanded")
    L.num("**Transfer.** Use the distributive property to compute $6 \\times 103$ in your head as $6(100 + 3)$.",
          618, "6*(100 + 3)",
          [(603, "Multiply $6$ by the $3$ too: $6 \\times 3 = 18$."),
           (609, "$6 \\times 100 = 600$ and $6 \\times 3 = 18$; add them.")],
          ["$6 \\times 100 = 600$.", "$6 \\times 3 = 18$."],
          "$6(100 + 3) = 600 + 18 = 618$.")
    L.expr("**Transfer.** A garden is $4$ m wide and $x + 6$ m long. Write its area, expanded.",
           "4*x + 24", "4*(x + 6)",
           [("4*x + 6", "The width multiplies the whole length, including the $6$."),
            ("x + 24", "The width multiplies the $x$ too.")],
           ["Area is width times length: $4(x + 6)$.", "Distribute the $4$."],
           "$4(x + 6) = 4x + 24$ square metres.", form="expanded")
    return L


def simplify_expressions() -> Lesson:
    L = Lesson("simplify-expressions", "Clean it up",
               "Simplify expressions by distributing first, then combining like terms.")
    L.num("If $x = 2$, what is $3(x + 1) + 2x$?", 13, "3*(2 + 1) + 2*2",
          [(11, "Bracket first: $x + 1 = 3$, then $3 \\times 3 = 9$, then add $2x = 4$."),
           (10, "$3(x + 1)$ with $x = 2$ is $3 \\times 3 = 9$.")],
          ["$3(2 + 1) = 9$.", "$2x = 4$. Add them."],
          "$3(3) + 4 = 9 + 4 = 13$.")
    L.explain("To **simplify**, work in two moves:\n\n1. **Distribute** to clear the brackets.\n2. **Combine** like terms.\n\n"
              "$3(x + 1) + 2x = 3x + 3 + 2x = 5x + 3$. Check with $x = 2$: $5(2) + 3 = 13$. Same answer.")
    L.order("Put the steps for simplifying $2(x + 4) + 3x$ in order.",
            ["$2(x + 4) + 3x$", "$2x + 8 + 3x$", "$5x + 8$"], [2, 0, 1],
            ["Distribute before combining.", "Start from the original expression."],
            "Start with $2(x + 4) + 3x$, distribute to $2x + 8 + 3x$, then combine to $5x + 8$.")
    L.expr("Simplify $2(x + 4) + 3x$.", "5*x + 8", "2*(x + 4) + 3*x",
           [("5*x + 4", "The $2$ multiplies the $4$ too: $2 \\times 4 = 8$."),
            ("6*x + 8", "$2x + 3x = 5x$.")],
           ["Distribute: $2x + 8 + 3x$.", "Combine $2x + 3x$."],
           "$2x + 8 + 3x = 5x + 8$.", form="simplified")
    L.expr("Simplify $4(2x - 1) - 3$.", "8*x - 7", "4*(2*x - 1) - 3",
           [("8*x - 4", "Don't forget the $-3$ at the end: $-4 - 3 = -7$."),
            ("8*x - 1 - 3", "The $4$ multiplies the $-1$ too, and then combine the numbers.")],
           ["Distribute: $8x - 4 - 3$.", "$-4 - 3 = -7$."],
           "$8x - 4 - 3 = 8x - 7$.", form="simplified")
    L.expr("Simplify $5x - 2(x + 3)$.", "3*x - 6", "5*x - 2*(x + 3)",
           [("3*x + 6", "The $-2$ multiplies the $+3$, giving $-6$."),
            ("3*x + 3", "Distribute the $-2$ to both terms in the bracket.")],
           ["$-2(x + 3) = -2x - 6$.", "$5x - 2x = 3x$."],
           "$5x - 2x - 6 = 3x - 6$.", form="simplified")
    L.expr("Simplify $3(x + 2) + 2(x - 1)$.", "5*x + 4", "3*(x + 2) + 2*(x - 1)",
           [("5*x + 1", "Distribute both: $3 \\times 2 = 6$ and $2 \\times (-1) = -2$."),
            ("5*x + 8", "$2(x - 1)$ gives $-2$, not $+2$.")],
           ["$3x + 6 + 2x - 2$.", "$x$ terms: $5x$. Numbers: $6 - 2$."],
           "$3x + 6 + 2x - 2 = 5x + 4$.", form="simplified")
    L.tf("True or false: $2(x + 3) - 2x$ simplifies to $6$.", True,
         "Right: $2x + 6 - 2x = 6$. The $x$'s cancel.",
         "Distribute: $2x + 6 - 2x$. What happens to $2x - 2x$?",
         ["Distribute first.", "$2x - 2x = 0$."],
         "$2(x + 3) - 2x = 2x + 6 - 2x = 6$, for every $x$.")
    L.expr("**Transfer.** A shop sells $x$ shirts at $12$ dollars and $x$ hats at $8$ dollars, then pays $5$ dollars delivery on each shirt. Simplify the money left: $12x + 8x - 5x$.",
           "15*x", "12*x + 8*x - 5*x",
           [("25*x", "The delivery $5x$ is subtracted."),
            ("15", "The $x$ stays: it's per item.")],
           ["$12 + 8 - 5 = ?$", "Keep the $x$."],
           "$12x + 8x - 5x = 15x$ dollars.", form="simplified")
    L.expr("**Transfer.** A frame is a rectangle $x + 3$ wide and $2x$ tall. Write its perimeter $2(x + 3) + 2(2x)$, simplified.",
           "6*x + 6", "2*(x + 3) + 2*(2*x)",
           [("6*x + 3", "Distribute: $2(x + 3) = 2x + 6$."),
            ("4*x + 6", "$2(2x) = 4x$; add it to $2x$.")],
           ["$2x + 6 + 4x$.", "Combine $2x + 4x$."],
           "$2x + 6 + 4x = 6x + 6$.", form="simplified")
    return L


LESSONS = [variables_expressions, evaluate_expressions, combine_like_terms, distributive_property, simplify_expressions]

if __name__ == "__main__":
    for make in LESSONS:
        lesson = make().to_dict()
        write_json(PIPELINE / "drafts" / f"{lesson['skillId']}.json", lesson)
        print(f"wrote {lesson['skillId']}: {len(lesson['steps'])} steps")
