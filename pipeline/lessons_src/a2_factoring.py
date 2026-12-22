"""Hand-written lessons for Algebra 2, unit 3 (Factoring). Original content.

Run: python pipeline/lessons_src/a2_factoring.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402


def factor_gcf() -> Lesson:
    L = Lesson("factor-gcf", "Pull it out front",
               "Undo the distributive property by pulling out the biggest shared factor.")
    L.mc("You're packing $12$ pens and $18$ pencils into identical bags with nothing left over. What's the most bags you can make?",
         [("$6$", ""), ("$3$", "That works, but you can make more bags."), ("$12$", "$18$ pencils don't split evenly into $12$ bags."), ("$2$", "That works, but you can make more bags.")],
         0, ["The number of bags has to divide both $12$ and $18$.", "Try $6$: $12 = 6 \\cdot 2$ and $18 = 6 \\cdot 3$."],
         "$6$ is the greatest common factor: $6$ bags, each with $2$ pens and $3$ pencils. So $12 + 18 = 6(2 + 3)$.")
    L.explain("**Factoring** is multiplying in reverse: start with the answer and find what was multiplied.\n\n"
              "$$\\begin{aligned}12x + 18 &= 6 \\cdot 2x + 6 \\cdot 3 \\\\ &= 6(2x + 3)\\end{aligned}$$\n\nFirst move, every time: pull out the **greatest common factor**. Multiply back to check.")
    L.expr("Factor $5x + 20$.", "5*(x + 4)", "5*x + 20",
           [("5*(x + 20)", "Divide the $20$ by $5$ as well."), ("5*(x + 15)", "$20 \\div 5 = 4$.")],
           ["What number goes into both $5$ and $20$?", "$5 \\cdot x$ and $5 \\cdot 4$."],
           "$5 \\cdot x + 5 \\cdot 4 = 5(x + 4)$.", form="factored")
    L.expr("Factor $14x - 21$ completely.", "7*(2*x - 3)", "14*x - 21",
           [("7*(2*x + 3)", "Keep the minus."), ("7*(2*x - 21)", "Divide the $21$ by $7$ too.")],
           ["$14 = 7 \\cdot 2$ and $21 = 7 \\cdot 3$.", "Pull the $7$ out front."],
           "$7 \\cdot 2x - 7 \\cdot 3 = 7(2x - 3)$.", form="factored")
    L.explain("Letters can be shared too. $x^2$ is $x \\cdot x$, so $x^2$ and $3x$ share one $x$:\n\n$$x^2 + 3x = x(x + 3)$$\n\n"
              "Take the **smallest power** that shows up in every term.")
    L.expr("Factor $x^2 - 7x$.", "x*(x - 7)", "x**2 - 7*x",
           [("x*(x + 7)", "Keep the minus."), ("x*(x**2 - 7)", "One $x$ comes out of $x^2$, leaving just $x$.")],
           ["Both terms have at least one $x$.", "$x \\cdot x - x \\cdot 7$."],
           "$x \\cdot x - x \\cdot 7 = x(x - 7)$.", form="factored")
    L.expr("Factor $6x^2 + 9x$ completely.", "3*x*(2*x + 3)", "6*x**2 + 9*x",
           [("3*x*(2*x + 9)", "Divide the $9$ by $3$ too."), ("3*x*(3*x + 2)", "$6x^2 = 3x \\cdot 2x$ and $9x = 3x \\cdot 3$.")],
           ["Numbers: what goes into $6$ and $9$?", "Letters: both have one $x$. So pull out $3x$."],
           "$3x \\cdot 2x + 3x \\cdot 3 = 3x(2x + 3)$.", form="factored")
    L.mc("What is the **greatest** common factor of $4x^3$ and $4x^2$?",
         [("$4x^2$", ""), ("$4x$", "Shared, but not the greatest: there's another $x$ in both."), ("$4$", "Shared, but both have $x$'s too."), ("$4x^3$", "$4x^2$ only has two $x$'s.")],
         0, ["Both have a $4$.", "Smallest power of $x$ that's in both: $x^2$."],
         "So $4x^3 - 4x^2 = 4x^2 \\cdot x - 4x^2 \\cdot 1 = 4x^2(x - 1)$. When a whole term comes out, it leaves a $1$ behind, not a $0$.")
    L.expr("Factor $10x^3 + 5x^2$ completely.", "5*x**2*(2*x + 1)", "10*x**3 + 5*x**2",
           [("5*x**2*(2*x)", "The second term leaves a $1$ behind."), ("5*x**2*(2*x + 5)", "$5x^2 \\div 5x^2 = 1$.")],
           ["Shared: $5$ and $x^2$.", "$10x^3 = 5x^2 \\cdot 2x$ and $5x^2 = 5x^2 \\cdot 1$."],
           "$5x^2(2x + 1)$.", form="factored")
    L.order("Put the steps for factoring in order.",
            ["Find the biggest number that divides every term", "Find the smallest power of $x$ in every term", "Write that common factor in front of brackets", "Multiply back to check"],
            [2, 0, 3, 1], ["You need the common factor before you can write it.", "Checking comes last."],
            "Number, letter, write it, check it.")
    L.expr("**Transfer.** A ball's height after $x$ seconds is $20x - 5x^2$ metres. Factor it.", "5*x*(4 - x)", "20*x - 5*x**2",
           [("5*x*(4 + x)", "Keep the minus."), ("5*(4*x - x)", "$5x^2 = 5x \\cdot x$.")],
           ["Shared: $5$ and one $x$.", "$5x \\cdot 4 - 5x \\cdot x$."],
           "$5x(4 - x)$. That form shows it's on the ground at $x = 0$ and $x = 4$. You'll use that soon.", form="factored")
    return L


def factor_trinomials() -> Lesson:
    L = Lesson("factor-trinomials", "The two-number puzzle",
               "Factor x² + bx + c by finding two numbers that multiply to c and add to b.")
    L.mc("Puzzle: two numbers **multiply** to $12$ and **add** to $7$. Which two?",
         [("$3$ and $4$", ""), ("$2$ and $6$", "They multiply to $12$ but add to $8$."), ("$1$ and $12$", "They add to $13$."), ("$5$ and $2$", "They add to $7$ but multiply to $10$.")],
         0, ["List pairs that multiply to $12$: $1 \\cdot 12$, $2 \\cdot 6$, $3 \\cdot 4$.", "Which pair adds to $7$?"],
         "$3 \\cdot 4 = 12$ and $3 + 4 = 7$.")
    L.explain("That puzzle **is** factoring. When you fill the box for $(x + 3)(x + 4)$:\n\n"
              "$$\\begin{aligned}&x^2 + \\underbrace{(3 + 4)}_{\\text{add}}x + \\underbrace{3 \\cdot 4}_{\\text{multiply}} \\\\ &= x^2 + 7x + 12\\end{aligned}$$\n\n"
              "So to go backwards, find two numbers that **multiply to the last** and **add to the middle**.")
    L.expr("Factor $x^2 + 5x + 6$.", "(x + 2)*(x + 3)", "x**2 + 5*x + 6",
           [("(x + 1)*(x + 6)", "$1 + 6 = 7$. You need a sum of $5$."), ("(x + 5)*(x + 1)", "They have to multiply to $6$.")],
           ["Pairs that multiply to $6$: $1 \\cdot 6$ and $2 \\cdot 3$.", "Which pair adds to $5$?"],
           "$2 \\cdot 3 = 6$ and $2 + 3 = 5$: $(x + 2)(x + 3)$.", form="factored")
    L.expr("Factor $x^2 + 9x + 20$.", "(x + 4)*(x + 5)", "x**2 + 9*x + 20",
           [("(x + 2)*(x + 10)", "$2 + 10 = 12$."), ("(x + 1)*(x + 20)", "$1 + 20 = 21$.")],
           ["$1 \\cdot 20$, $2 \\cdot 10$, $4 \\cdot 5$.", "Sum of $9$."],
           "$4 \\cdot 5 = 20$ and $4 + 5 = 9$.", form="factored")
    L.explain("The **signs** tell you what to look for:\n\n- Last is **positive**: both numbers have the same sign, the sign of the middle.\n"
              "- Last is **negative**: one of each.\n\n$x^2 - 8x + 15$: multiply to $+15$, add to $-8$, so $-3$ and $-5$.")
    L.expr("Factor $x^2 - 8x + 15$.", "(x - 3)*(x - 5)", "x**2 - 8*x + 15",
           [("(x + 3)*(x + 5)", "Those add to $+8$."), ("(x - 1)*(x - 15)", "Those add to $-16$.")],
           ["Both negative: they multiply to $+15$.", "$-3$ and $-5$."],
           "$(-3)(-5) = 15$ and $-3 - 5 = -8$.", form="factored")
    L.expr("Factor $x^2 + 2x - 8$.", "(x + 4)*(x - 2)", "x**2 + 2*x - 8",
           [("(x - 4)*(x + 2)", "Those add to $-2$. Swap the signs."), ("(x + 8)*(x - 1)", "Those add to $7$."), ("(x + 4)*(x + 2)", "Those multiply to $+8$.")],
           ["One positive, one negative.", "The bigger one is positive, since they add to $+2$."],
           "$4 \\cdot (-2) = -8$ and $4 - 2 = 2$.", form="factored")
    L.expr("Factor $x^2 - 3x - 10$.", "(x - 5)*(x + 2)", "x**2 - 3*x - 10",
           [("(x + 5)*(x - 2)", "Those add to $+3$. Swap the signs."), ("(x - 10)*(x + 1)", "Those add to $-9$.")],
           ["One of each sign.", "They add to $-3$, so the bigger one is negative."],
           "$-5 \\cdot 2 = -10$ and $-5 + 2 = -3$.", form="factored")
    L.tf("True or false: $x^2 + 4x + 5$ factors with whole numbers.", False,
         "Try the pairs: $1 \\cdot 5$ adds to $6$, and $-1 \\cdot -5$ adds to $-6$.", "Right: no pair multiplies to $5$ and adds to $4$.",
         ["What multiplies to $5$?", "Only $1 \\cdot 5$ and $(-1)(-5)$. Do they add to $4$?"],
         "Not everything factors with whole numbers. Later on, the quadratic formula handles the rest.")
    L.expr("Common factor first! Factor $2x^2 + 14x + 24$ completely.", "2*(x + 3)*(x + 4)", "2*x**2 + 14*x + 24",
           [("(x + 3)*(x + 4)", "Don't drop the $2$ you pulled out."), ("2*(x + 2)*(x + 6)", "Those add to $8$. After pulling out $2$ the middle is $7$.")],
           ["Pull out $2$: $2(x^2 + 7x + 12)$.", "Multiply to $12$, add to $7$."],
           "$2(x^2 + 7x + 12) = 2(x + 3)(x + 4)$.", form="factored")
    L.expr("**Transfer.** A rug has area $x^2 + 11x + 30$ and its sides are both $x$ plus a whole number. Write the area as length times width.",
           "(x + 5)*(x + 6)", "x**2 + 11*x + 30",
           [("(x + 3)*(x + 10)", "Those add to $13$."), ("(x + 2)*(x + 15)", "Those add to $17$.")],
           ["Multiply to $30$, add to $11$.", "$5$ and $6$."],
           "$(x + 5)(x + 6)$: the rug is $x + 5$ by $x + 6$.", form="factored")
    return L


def difference_of_squares() -> Lesson:
    L = Lesson("difference-of-squares", "No middle, no problem",
               "Factor differences of squares and perfect square trinomials on sight.")
    L.num("A $10$ by $10$ sheet of card has a $3$ by $3$ corner cut off. What area is left?", 91, "10**2 - 3**2",
          [(49, "That's $(10 - 3)^2$. Only the small corner is missing."), (94, "The corner is $3 \\cdot 3 = 9$.")],
          ["$10^2 - 3^2$.", "$100 - 9$."],
          "$100 - 9 = 91$. And look: $(10 + 3)(10 - 3) = 13 \\cdot 7 = 91$ as well.")
    L.explain("Slice that L-shape and rearrange it, and you always get a rectangle:\n\n$$a^2 - b^2 = (a + b)(a - b)$$\n\n"
              "When you see **square minus square** and no middle term, write one bracket with $+$ and one with $-$.")
    L.expr("Factor $x^2 - 25$.", "(x + 5)*(x - 5)", "x**2 - 25",
           [("(x - 5)**2", "That has a middle term: $x^2 - 10x + 25$."), ("(x + 5)**2", "One plus, one minus.")],
           ["$25 = 5^2$.", "One bracket with $+5$, one with $-5$."],
           "$x^2 - 5^2 = (x + 5)(x - 5)$.", form="factored")
    L.expr("Factor $x^2 - 81$.", "(x + 9)*(x - 9)", "x**2 - 81",
           [("(x - 9)**2", "One plus, one minus.")],
           ["What squared is $81$?", "$9$."],
           "$81 = 9^2$, so $(x + 9)(x - 9)$.", form="factored")
    L.expr("Factor $4x^2 - 9$.", "(2*x + 3)*(2*x - 3)", "4*x**2 - 9",
           [("(4*x + 3)*(4*x - 3)", "$(4x)^2$ would be $16x^2$. What squared is $4x^2$?"), ("(2*x - 3)**2", "One plus, one minus.")],
           ["$4x^2 = (2x)^2$ and $9 = 3^2$.", "$(2x + 3)(2x - 3)$."],
           "$(2x)^2 - 3^2 = (2x + 3)(2x - 3)$.", form="factored")
    L.tf("True or false: $x^2 + 16 = (x + 4)(x + 4)$.", False,
         "Expand it: $(x + 4)(x + 4) = x^2 + 8x + 16$.", "Right. A **sum** of squares doesn't factor like this.",
         ["Expand the right side.", "There's a middle term: $8x$."],
         "Only a difference works. $x^2 + 16$ can't be factored with real numbers.")
    L.explain("The other pattern to spot is a **perfect square**: the first and last are squares, and the middle is **double** the product.\n\n"
              "$$x^2 + 10x + 25 = (x + 5)^2$$\n\nbecause $2 \\cdot 5 = 10$.")
    L.expr("Factor $x^2 - 12x + 36$.", "(x - 6)**2", "x**2 - 12*x + 36",
           [("(x + 6)**2", "The middle is negative."), ("(x + 6)*(x - 6)", "That has no middle term.")],
           ["$36 = 6^2$, and $12 = 2 \\cdot 6$.", "The middle is minus."],
           "$(x - 6)(x - 6) = (x - 6)^2$.", form="factored")
    L.match("Match each one to its factored form.",
            [("$x^2 - 49$", "$(x + 7)(x - 7)$"), ("$x^2 + 14x + 49$", "$(x + 7)^2$"), ("$x^2 - 14x + 49$", "$(x - 7)^2$"), ("$x^2 + 50x + 49$", "$(x + 1)(x + 49)$")],
            [3, 0, 2, 1], ["No middle term: difference of squares.", "Middle of $14 = 2 \\cdot 7$: perfect square."],
            "All end in $49$, but the middle term decides.")
    L.expr("Common factor first. Factor $3x^2 - 12$ completely.", "3*(x + 2)*(x - 2)", "3*x**2 - 12",
           [("(x + 2)*(x - 2)", "Keep the $3$ out front."), ("3*(x - 2)**2", "One plus, one minus.")],
           ["Pull out $3$: $3(x^2 - 4)$.", "$x^2 - 4$ is a difference of squares."],
           "$3(x^2 - 4) = 3(x + 2)(x - 2)$.", form="factored")
    L.num("**Transfer.** Work out $52^2 - 48^2$ without squaring anything big.", 400, "(52 + 48)*(52 - 48)",
          [(16, "That's $(52 - 48)^2$."), (100, "Multiply by the difference too: $100 \\cdot 4$.")],
          ["$(52 + 48)(52 - 48)$.", "$100 \\cdot 4$."],
          "$100 \\cdot 4 = 400$.")
    return L


def factor_leading_coefficient() -> Lesson:
    L = Lesson("factor-leading-coefficient", "Split the middle",
               "Factor ax² + bx + c by splitting the middle term with the box.")
    L.explain("Now there's a number in front of $x^2$, like $2x^2 + 7x + 3$. The box still works. Two corners are known: $2x^2$ and $3$. "
              "The other two have to **add** to $7x$.\n\nHere's the trick: they also **multiply** to $2 \\cdot 3 = 6$.")
    L.mc("For $2x^2 + 7x + 3$: which two numbers multiply to $6$ and add to $7$?",
         [("$1$ and $6$", ""), ("$2$ and $3$", "They add to $5$."), ("$3$ and $4$", "They multiply to $12$."), ("$-1$ and $-6$", "They add to $-7$.")],
         0, ["Pairs for $6$: $1 \\cdot 6$, $2 \\cdot 3$.", "Sum of $7$."],
         "$1 \\cdot 6 = 6$ and $1 + 6 = 7$. So split $7x$ into $x$ and $6x$.")
    L.explain("Put $6x$ and $x$ in the empty boxes and read off what's shared:\n\n"
              "$$\\begin{aligned}&2x^2 + 6x + x + 3 \\\\ &= 2x(x + 3) + 1(x + 3) \\\\ &= (2x + 1)(x + 3)\\end{aligned}$$\n\nBoth pieces share $(x + 3)$. If they don't match, recheck the split.")
    L.order("Put the steps for factoring $2x^2 + 7x + 3$ in order.",
            ["$2x^2 + 7x + 3$", "$2x^2 + 6x + x + 3$", "$2x(x + 3) + 1(x + 3)$", "$(2x + 1)(x + 3)$"], [2, 0, 3, 1],
            ["Split the middle before you group.", "The shared bracket comes out last."],
            "Split, group, pull out the shared bracket.")
    L.expr("Factor $2x^2 + 5x + 3$.", "(2*x + 3)*(x + 1)", "2*x**2 + 5*x + 3",
           [("(2*x + 1)*(x + 3)", "That gives a middle of $7x$."), ("(x + 2)*(x + 3)", "That starts with $x^2$, not $2x^2$.")],
           ["Multiply to $2 \\cdot 3 = 6$, add to $5$: $2$ and $3$.", "$2x^2 + 2x + 3x + 3 = 2x(x + 1) + 3(x + 1)$."],
           "$2x(x + 1) + 3(x + 1) = (2x + 3)(x + 1)$.", form="factored")
    L.expr("Factor $3x^2 + 10x + 8$.", "(3*x + 4)*(x + 2)", "3*x**2 + 10*x + 8",
           [("(3*x + 2)*(x + 4)", "That gives a middle of $14x$."), ("(3*x + 8)*(x + 1)", "That gives a middle of $11x$.")],
           ["Multiply to $24$, add to $10$: $4$ and $6$.", "$3x^2 + 6x + 4x + 8$."],
           "$3x(x + 2) + 4(x + 2) = (3x + 4)(x + 2)$.", form="factored")
    L.expr("Factor $2x^2 - 7x + 6$.", "(2*x - 3)*(x - 2)", "2*x**2 - 7*x + 6",
           [("(2*x + 3)*(x + 2)", "The middle is negative."), ("(2*x - 2)*(x - 3)", "That gives a middle of $-8x$.")],
           ["Multiply to $12$, add to $-7$: $-3$ and $-4$.", "$2x^2 - 4x - 3x + 6$."],
           "$2x(x - 2) - 3(x - 2) = (2x - 3)(x - 2)$.", form="factored")
    L.expr("Factor $5x^2 + 13x - 6$.", "(5*x - 2)*(x + 3)", "5*x**2 + 13*x - 6",
           [("(5*x + 2)*(x - 3)", "That gives $-13x$. Swap the signs."), ("(5*x - 3)*(x + 2)", "That gives a middle of $7x$.")],
           ["Multiply to $-30$, add to $13$: $15$ and $-2$.", "$5x^2 + 15x - 2x - 6$."],
           "$5x(x + 3) - 2(x + 3) = (5x - 2)(x + 3)$.", form="factored")
    L.mc("Before you split anything: what should you do first with $6x^2 + 15x + 6$?",
         [("Pull out the $3$", ""), ("Split $15x$ into $12x$ and $3x$", "That works, but the numbers are smaller if you pull out $3$ first."), ("Take the square root", "It isn't a perfect square.")],
         0, ["Do $6$, $15$ and $6$ share a factor?", "They're all multiples of $3$."],
         "$3(2x^2 + 5x + 2)$, and then $3(2x + 1)(x + 2)$. Common factor first keeps the numbers small.")
    L.expr("**Transfer.** A garden has area $2x^2 + 9x + 10$ and one side is $x + 2$. What's the other side?", "2*x + 5", "cancel((2*x**2 + 9*x + 10)/(x + 2))",
           [("2*x + 10", "The last corner is $2 \\cdot 5 = 10$."), ("x + 5", "The first corner needs $2x \\cdot x$.")],
           ["$2x^2 = x \\cdot 2x$.", "$10 = 2 \\cdot 5$."],
           "$(x + 2)(2x + 5) = 2x^2 + 5x + 4x + 10$. It checks.", form="simplified")
    return L


def solve_by_factoring() -> Lesson:
    L = Lesson("solve-by-factoring", "When is it zero?",
               "Solve quadratic equations by factoring and setting each factor to zero.")
    L.mc("Two secret numbers multiply to $0$. What do you know for sure?",
         [("At least one of them is $0$", ""), ("Both are $0$", "$5 \\cdot 0 = 0$, so only one has to be."), ("They're opposites", "$3 \\cdot (-3) = -9$."), ("Nothing", "Try to make $0$ without using $0$. You can't.")],
         0, ["Try some: $5 \\cdot 0$, $0 \\cdot 8$.", "Can you get $0$ without a $0$?"],
         "The only way to multiply to $0$ is to have a $0$ in there.")
    L.explain("That's the whole method. If $(x - 3)(x + 2) = 0$, then one bracket **is** $0$:\n\n"
              "$$x - 3 = 0 \\;\\text{ or }\\; x + 2 = 0$$\n\nso $x = 3$ or $x = -2$. **Two answers**, and both work. It only works when the other side is $0$.")
    L.num("Solve $(x - 4)(x + 1) = 0$. What is the **larger** solution?", 4, "solve((x - 4)*(x + 1), x)[1]",
          [(-4, "$x - 4 = 0$ when $x = 4$."), (-1, "That's the smaller one."), (1, "$x + 1 = 0$ gives $x = -1$.")],
          ["Set each bracket to $0$.", "$x - 4 = 0$ or $x + 1 = 0$."],
          "$x = 4$ or $x = -1$. The larger is $4$.")
    L.plot_points("The curve $y = x^2 - 2x - 3$ is drawn. The equation $x^2 - 2x - 3 = 0$ asks where its height is $0$. Tap **both** places it crosses the $x$-axis.",
                  [(-1, 0), (3, 0)], "solve([y - (x**2 - 2*x - 3), y], [x, y])", {"x": [-4, 6], "y": [-5, 6]},
                  ["Height $0$ means on the $x$-axis.", "It factors as $(x + 1)(x - 3)$."],
                  "It crosses at $x = -1$ and $x = 3$: the two solutions. A curve can hit the axis twice, which is why there are two answers.",
                  lines=[{"sympy": "x**2 - 2*x - 3", "tex": "y = x^2 - 2x - 3"}])
    L.num("Solve $x^2 + 7x + 10 = 0$. What is the **smaller** solution?", -5, "solve(x**2 + 7*x + 10, x)[0]",
          [(5, "$x + 5 = 0$ gives a negative."), (-2, "That's the larger one: $-2$ is greater than $-5$."), (2, "$x + 2 = 0$ gives $x = -2$.")],
          ["Factor: multiply to $10$, add to $7$.", "$(x + 2)(x + 5) = 0$."],
          "$(x + 2)(x + 5) = 0$, so $x = -2$ or $x = -5$. The smaller is $-5$.")
    L.num("Solve $x^2 - x - 12 = 0$. What is the **positive** solution?", 4, "solve(x**2 - x - 12, x)[1]",
          [(3, "$x + 3 = 0$ gives $x = -3$. The positive one is from $x - 4$."), (-3, "That's the negative one."), (12, "Factor first: multiply to $-12$, add to $-1$.")],
          ["$(x - 4)(x + 3) = 0$.", "$x - 4 = 0$."],
          "$x = 4$ or $x = -3$.")
    L.explain("If the other side isn't $0$, **make it $0$ first**:\n\n$$\\begin{aligned}x^2 &= 5x \\\\ x^2 - 5x &= 0 \\\\ x(x - 5) &= 0\\end{aligned}$$\n\n"
              "so $x = 0$ or $x = 5$. Don't divide by $x$: you'd lose the answer $x = 0$.")
    L.num("Solve $x^2 = 8x$. What is the solution that **isn't** $0$?", 8, "solve(Eq(x**2, 8*x), x)[1]",
          [(-8, "$x - 8 = 0$ gives $+8$."), (4, "Move everything over: $x^2 - 8x = 0$. Then factor out $x$.")],
          ["$x^2 - 8x = 0$.", "$x(x - 8) = 0$."],
          "$x(x - 8) = 0$, so $x = 0$ or $x = 8$.")
    L.num("Solve $x^2 + 3x = 18$. What is the **positive** solution?", 3, "solve(Eq(x**2 + 3*x, 18), x)[1]",
          [(6, "$x + 6 = 0$ gives $-6$."), (-6, "That's the negative one."), (18, "Make one side $0$ first.")],
          ["$x^2 + 3x - 18 = 0$.", "Multiply to $-18$, add to $3$: $6$ and $-3$."],
          "$(x + 6)(x - 3) = 0$, so $x = -6$ or $x = 3$.")
    L.slider("Slide $b$ until the curve $y = x^2 + bx - 6$ crosses the axis at **both** rings, $x = -3$ and $x = 2$.",
             "x**2 + b*x - 6", "y = x^2 + {b}x - 6", [("b", -5, 5, 1, -2)], {"b": 1}, [(-3, 0), (2, 0)], {"x": [-6, 6], "y": [-9, 7]},
             ["If it crosses at $-3$ and $2$, it factors as $(x + 3)(x - 2)$.", "The middle is $-2x + 3x$."],
             "$(x + 3)(x - 2) = x^2 + x - 6$, so $b = 1$. Solutions and factors are the same information.")
    L.num("**Transfer.** A garden is $3$ m longer than it is wide, and its area is $40$ m². So $x(x + 3) = 40$. How wide is it, in metres?",
          5, "solve(Eq(x*(x + 3), 40), x)[1]",
          [(8, "That's the length."), (-8, "A width can't be negative."), (40, "Expand first and make one side $0$.")],
          ["$x^2 + 3x - 40 = 0$.", "Multiply to $-40$, add to $3$: $8$ and $-5$."],
          "$(x + 8)(x - 5) = 0$, so $x = 5$ or $x = -8$. A width can't be negative, so it's $5$ m by $8$ m.")
    return L


LESSONS = [factor_gcf, factor_trinomials, difference_of_squares, factor_leading_coefficient, solve_by_factoring]


if __name__ == "__main__":
    for make in LESSONS:
        lesson = make()
        write_json(PIPELINE / "drafts" / f"{lesson.skill_id}.json", lesson.to_dict())
        print("wrote", lesson.skill_id, len(lesson.steps), "steps")
