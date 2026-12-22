"""Hand-written lessons for Algebra 2, unit 5 (Quadratics). Original content.

Run: python pipeline/lessons_src/a2_quadratics.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402
from quad_steps import root  # noqa: E402


def parabolas() -> Lesson:
    L = Lesson("parabolas", "The shape of a throw",
               "Read the vertex, symmetry and direction of a parabola from its equation.")
    L.mc("You toss a ball up and it comes back down. Which shape is a graph of its height over time?",
         [("A hill: up, then down", ""), ("A straight line up", "It has to come back down."), ("A valley: down, then up", "It starts by going up."), ("A flat line", "Its height changes.")],
         0, ["Does the ball go up first or down first?", "Then what?"],
         "Up, slowing to a stop at the top, then down. That curve is a **parabola**.")
    L.explain("The graph of $y = ax^2 + bx + c$ is a **parabola**.\n\n- $a$ positive: opens **up**, like a valley.\n- $a$ negative: opens **down**, like a hill.\n\n"
              "The turning point is the **vertex**. The left and right halves are mirror images.")
    L.match("Match each equation to its parabola.",
            [("$y = 2x^2 + 1$", "opens up, crosses the $y$-axis at $1$"), ("$y = -x^2 + 1$", "opens down, crosses the $y$-axis at $1$"),
             ("$y = x^2 - 3$", "opens up, crosses the $y$-axis at $-3$"), ("$y = -2x^2 - 3$", "opens down, crosses the $y$-axis at $-3$")],
            [3, 0, 2, 1], ["The number in front of $x^2$ tells you up or down.", "Put in $x = 0$ to find where it crosses the $y$-axis."],
            "The sign of $a$ gives the direction. At $x = 0$ only $c$ is left, so $c$ is where it crosses the $y$-axis.",
            # (which way it opens, height at x = 0)
            sympy=([f"(sign(diff({q}, x, 2)), ({q}).subs(x, 0))" for q in ("2*x**2 + 1", "-x**2 + 1", "x**2 - 3", "-2*x**2 - 3")], ["(1, 1)", "(-1, 1)", "(1, -3)", "(-1, -3)"]))
    L.num("This parabola crosses the $x$-axis at $1$ and $5$. What is the $x$-value of its vertex?", 3, "(1 + 5)/2",
          [(4, "That's how far apart they are. What's halfway between $1$ and $5$?"), (6, "Halfway is the sum divided by $2$."), (-4, "That's the height. The question asks for $x$.")],
          ["The two sides are mirror images.", "So the vertex is halfway between $1$ and $5$."],
          "Halfway between $1$ and $5$ is $\\frac{1 + 5}{2} = 3$.",
          plot={"f": "x**2 - 6*x + 5", "tex": "y = x^2 - 6x + 5", "ask": "vertexX", "show": True})
    L.explain("Halfway always lands on the same formula, even when it never crosses the axis:\n\n$$x = \\frac{-b}{2a}$$\n\n"
              "Then put that $x$ back into the equation to get the height.")
    L.num("What is the $x$-value of the vertex of $y = x^2 - 8x + 3$?", 4, "-(-8)/(2*1)",
          [(-4, "$b$ is $-8$, so $-b$ is $+8$."), (8, "Divide by $2a$ as well.")],
          ["$a = 1$ and $b = -8$.", "$\\frac{-(-8)}{2 \\cdot 1}$."],
          "$\\frac{8}{2} = 4$.")
    L.num("Now the height. What is the $y$-value of the vertex of $y = x^2 - 4x + 1$?", -3, "2**2 - 4*2 + 1",
          [(2, "That's the $x$-value. Put it back in."), (1, "That's where it crosses the $y$-axis."), (13, "$x$ is $+2$ here, since $-b = 4$.")],
          ["First $x = \\frac{4}{2} = 2$.", "Then $2^2 - 4 \\cdot 2 + 1$."],
          "$x = 2$, and $4 - 8 + 1 = -3$. The vertex is $(2, -3)$.",
          plot={"f": "x**2 - 4*x + 1", "tex": "y = x^2 - 4x + 1", "ask": "vertexY"})
    L.plot_points("Tap the vertex of $y = -x^2 + 2x + 3$.", [(1, 4)], "solve([y - (-x**2 + 2*x + 3), -2*x + 2], [x, y])", {"x": [-5, 5], "y": [-5, 7]},
                  ["$x = \\frac{-2}{2 \\cdot (-1)} = 1$.", "Then the height: $-1 + 2 + 3$."],
                  "$x = 1$ and $y = -1 + 2 + 3 = 4$. It opens down, so $(1, 4)$ is the highest point.")
    L.plot_points("The vertex of this parabola is $(2, -3)$, and it goes through $(0, 1)$. Use the mirror: tap the matching point on the other side.",
                  [(4, 1)], "solve([y - 1, x - 2 - (2 - 0)], [x, y])", {"x": [-3, 7], "y": [-5, 6]},
                  ["$(0, 1)$ is $2$ to the left of the middle.", "The match is $2$ to the right, at the same height."],
                  "$2$ left of the middle matches $2$ right of it: $(4, 1)$.", lines=[{"sympy": "x**2 - 4*x + 1", "tex": "y = x^2 - 4x + 1"}])
    L.tf("True or false: the vertex of $y = -3x^2 + 12x$ is its lowest point.", False,
         "$a$ is $-3$. Which way does it open?", "Right. It opens down, so the vertex is the **highest** point.",
         ["Look at the sign of $a$.", "Negative opens down, like a hill."],
         "A hill has a top, not a bottom.")
    L.num("**Transfer.** A ball's height after $x$ seconds is $h = -5x^2 + 20x$ metres. What is the highest it gets?", 20, "-5*2**2 + 20*2",
          [(2, "That's **when** it's highest. How high is it then?"), (4, "That's when it lands.")],
          ["When: $x = \\frac{-20}{2 \\cdot (-5)} = 2$.", "How high: $-5 \\cdot 4 + 20 \\cdot 2$."],
          "It peaks at $x = 2$ seconds, at $-20 + 40 = 20$ metres.",
          plot={"f": "-5*x**2 + 20*x", "tex": "h = -5x^2 + 20x", "ask": "vertexY"})
    return L


def vertex_form() -> Lesson:
    L = Lesson("vertex-form", "The equation that shows its vertex",
               "Read and write parabolas as y = a(x − h)² + k.")
    L.slider("Slide $h$ and $k$ until the bottom of the curve sits on the ring at $(2, -3)$ and it passes through the other ring.",
             "(x - h)**2 + k", "y = (x - {h})^2 + ({k})", [("h", 0, 4, 1, 0), ("k", -5, 3, 1, 0)], {"h": 2, "k": -3}, [(2, -3), (4, 1)],
             {"x": [-5, 7], "y": [-6, 7]},
             ["$h$ slides it sideways. $k$ moves it up and down.", "What are the coordinates of the ring you want the bottom on?"],
             "$h = 2$ and $k = -3$: exactly the vertex $(2, -3)$.")
    L.explain("That's **vertex form**:\n\n$$y = a(x - h)^2 + k$$\n\nThe vertex is $(h, k)$. You can read it straight off.\n\n"
              "Watch the sign inside: $(x - 2)$ means $h = 2$, and $(x + 2)$ means $h = -2$.")
    L.mc("What is the vertex of $y = (x - 5)^2 + 2$?",
         [("$(5, 2)$", ""), ("$(-5, 2)$", "$x - 5$ is $0$ at $x = +5$."), ("$(2, 5)$", "$x$ comes from inside the bracket."), ("$(5, -2)$", "The $+ 2$ outside moves it up.")],
         0, ["Inside: when is $x - 5 = 0$?", "Outside: $+2$ is the height."],
         "$x - 5 = 0$ at $x = 5$, and the height there is $2$.")
    L.mc("What is the vertex of $y = -2(x + 1)^2 + 6$?",
         [("$(-1, 6)$", ""), ("$(1, 6)$", "$x + 1$ is $0$ at $x = -1$."), ("$(-2, 6)$", "$-2$ is the stretch. It doesn't move the vertex."), ("$(-1, -6)$", "The $+6$ is outside, so the height is $6$.")],
         0, ["When is $x + 1 = 0$?", "The $-2$ only flips and stretches."],
         "$(-1, 6)$. The $-2$ makes it open down and steeper, but the vertex stays put.")
    L.expr("The solid curve is $y = x^2$ moved. Write its equation in vertex form. $y = $ ?", "(x + 3)**2 - 1", "(x + 3)**2 - 1",
           [("(x - 3)**2 - 1", "Left $3$ is $(x + 3)$."), ("(x + 1)**2 - 3", "Left $3$, down $1$. Check which is which.")],
           ["The vertex is at $(-3, -1)$.", "$h = -3$ gives $(x + 3)$."],
           "Vertex $(-3, -1)$: $(x - (-3))^2 + (-1) = (x + 3)^2 - 1$.", form="vertex",
           plot={"f": "(x + 3)**2 - 1", "tex": "y = (x + 3)^2 - 1", "base": "x**2", "baseTex": "y = x^2", "by": [-3, -1], "ask": "moved", "show": True, "hideTex": True})
    L.explain("To get $a$, use one more point. Say the vertex is $(1, 2)$ and it goes through $(3, 10)$:\n\n"
              "$$\\begin{aligned}y &= a(x - 1)^2 + 2 \\\\ 10 &= a(3 - 1)^2 + 2 \\\\ 8 &= 4a\\end{aligned}$$\n\nso $a = 2$.")
    L.num("A parabola has vertex $(2, 1)$ and goes through $(4, 13)$. What is $a$ in $y = a(x - 2)^2 + 1$?", 3, "solve(Eq(a*(4 - 2)**2 + 1, 13), a)",
          [(6, "Square the $2$: $(4 - 2)^2 = 4$."), ("13/4", "Subtract the $1$ first."), (12, "Divide by $(4 - 2)^2 = 4$ too.")],
          ["Put in $x = 4$ and $y = 13$.", "$13 = 4a + 1$."],
          "$13 = a \\cdot 2^2 + 1$, so $4a = 12$ and $a = 3$.")
    L.expr("Vertex form can be multiplied out. Expand $y = (x - 3)^2 + 4$. $y = $ ?", "x**2 - 6*x + 13", "(x - 3)**2 + 4",
           [("x**2 + 13", "$(x - 3)^2$ has a middle term: $-6x$."), ("x**2 - 6*x - 5", "$(-3)^2$ is $+9$.")],
           ["$(x - 3)^2 = x^2 - 6x + 9$.", "Then add the $4$."],
           "$x^2 - 6x + 9 + 4 = x^2 - 6x + 13$.", form="expanded")
    L.expr("Expand $y = 2(x + 1)^2 - 5$. $y = $ ?", "2*x**2 + 4*x - 3", "2*(x + 1)**2 - 5",
           [("4*x**2 + 8*x - 1", "Square first. The $2$ isn't part of the square."), ("2*x**2 + 2*x - 3", "$(x + 1)^2 = x^2 + 2x + 1$, and then everything doubles.")],
           ["$(x + 1)^2 = x^2 + 2x + 1$.", "Double all of it, then subtract $5$."],
           "$2(x^2 + 2x + 1) - 5 = 2x^2 + 4x + 2 - 5 = 2x^2 + 4x - 3$.", form="expanded")
    L.tf("True or false: $y = (x - 4)^2 + 7$ never touches the $x$-axis.", True,
         "Right. Its lowest point is at height $7$.", "Where's the vertex, and which way does it open?",
         ["The vertex is $(4, 7)$.", "It opens up from there."],
         "The lowest it gets is $7$, so it never reaches $0$. That means $(x - 4)^2 + 7 = 0$ has no real solution.")
    L.num("**Transfer.** The curve of a skate ramp is $y = \\frac{1}{2}(x - 3)^2 + 1$, in metres. How low does the ramp get?", 1, "(3 - 3)**2/2 + 1",
          [(3, "That's **where** the lowest point is. How high is it there?"), ("11/2", "That's the height at $x = 0$.")],
          ["The bottom is the vertex.", "Read off $k$."],
          "The vertex is $(3, 1)$, so the lowest point is $1$ metre up.",
          plot={"f": "(x - 3)**2/2 + 1", "tex": "y = \\frac{1}{2}(x - 3)^2 + 1", "ask": "vertexY"})
    return L


def square_roots() -> Lesson:
    L = Lesson("solve-by-square-roots", "Undo the square",
               "Solve equations with a squared part by taking square roots, and keep both answers.")
    L.num("A square room has area $49$ m². How long is each wall, in metres?", 7, "sqrt(49)",
          [("49/4", "That would be the perimeter idea. What times itself is $49$?"), ("49/2", "Square root, not half: what times itself is $49$?")],
          ["Side times side is $49$.", "What number times itself is $49$?"],
          "$7 \\cdot 7 = 49$.")
    L.explain("A room can't have a negative side, but an **equation** can. Both of these work:\n\n$$7^2 = 49 \\qquad (-7)^2 = 49$$\n\n"
              "So $x^2 = 49$ has **two** solutions, $x = 7$ and $x = -7$. Write both at once as $x = \\pm 7$.")
    L.num("Solve $x^2 = 81$. What is the **negative** solution?", -9, root("x**2, 81", 0),
          [(9, "That's the positive one."), ("-81/2", "Square root, not half.")],
          ["What squared is $81$?", "$9$ and its opposite."],
          "$x = \\pm 9$. The negative one is $-9$.")
    L.tf("True or false: $x^2 = -25$ has the solution $x = -5$.", False,
         "Check it: $(-5)^2 = 25$, not $-25$.", "Right. No real number squares to a negative.",
         ["Work out $(-5)^2$.", "Can any number times itself be negative?"],
         "A square is never negative, so $x^2 = -25$ has no real solutions.")
    L.num("Get the square alone first. Solve $3x^2 - 5 = 43$. What is the **positive** solution?", 4, root("3*x**2 - 5, 43", 1),
          [(16, "That's $x^2$. Take the square root."), (-4, "That's the negative one."), (12, "Divide by $3$, then take the root.")],
          ["Add $5$: $3x^2 = 48$.", "Divide by $3$: $x^2 = 16$."],
          "$3x^2 = 48$, so $x^2 = 16$ and $x = \\pm 4$.")
    L.explain("A whole bracket can be squared. Same move, then finish each side:\n\n"
              "$$\\begin{aligned}(x - 3)^2 &= 25 \\\\ x - 3 &= \\pm 5\\end{aligned}$$\n\nso $x = 3 + 5 = 8$ or $x = 3 - 5 = -2$.")
    L.num("Solve $(x - 1)^2 = 36$. What is the **larger** solution?", 7, root("(x - 1)**2, 36", 1),
          [(6, "That's $x - 1$. Add the $1$ back."), (-5, "That's the smaller one."), (5, "$x - 1 = 6$, so **add** $1$."), ],
          ["$x - 1 = \\pm 6$.", "Use $+6$ for the larger one."],
          "$x - 1 = 6$ gives $7$, and $x - 1 = -6$ gives $-5$.")
    L.num("Solve $2(x + 4)^2 = 18$. What is the **smaller** solution?", -7, root("2*(x + 4)**2, 18", 0),
          [(-1, "That's the larger one."), (-13, "Divide by $2$ and take the root: $x + 4 = \\pm 3$.")],
          ["Divide by $2$: $(x + 4)^2 = 9$.", "$x + 4 = -3$ gives the smaller one."],
          "$x + 4 = \\pm 3$, so $x = -1$ or $x = -7$.")
    L.explain("Not every number has a neat square root. $x^2 = 7$ still has two answers, and you just leave them as roots:\n\n$$x = \\sqrt{7} \\;\\text{ or }\\; x = -\\sqrt{7}$$\n\n"
              "That's the **exact** answer. On the keypad, $\\sqrt{\\ }$ is on the **f(x)** page.")
    L.expr("Solve $x^2 = 11$. Enter the **positive** solution, exactly.", "sqrt(11)", root("x**2, 11", 1),
           [("11/2", "Square root, not half."), ("-sqrt(11)", "That's the negative one.")],
           ["$11$ isn't a perfect square.", "Leave it as a root. The key is on the f(x) page."],
           "$x = \\pm\\sqrt{11}$. A calculator says about $3.317$, but $\\sqrt{11}$ is exact.")
    L.expr("Solve $(x - 2)^2 = 5$. Enter the **larger** solution, exactly.", "2 + sqrt(5)", root("(x - 2)**2, 5", 1),
           [("sqrt(5) - 2", "$x - 2 = \\sqrt{5}$, so **add** $2$."), ("sqrt(7)", "The $2$ isn't under the root. Add it separately."), ("2 - sqrt(5)", "That's the smaller one.")],
           ["$x - 2 = \\pm\\sqrt{5}$.", "Add $2$ to both sides."],
           "$x = 2 + \\sqrt{5}$ or $x = 2 - \\sqrt{5}$.")
    L.num("**Transfer.** A stone dropped from a $45$ m cliff has fallen $5x^2$ metres after $x$ seconds. How many seconds until it lands?", 3, root("5*x**2, 45", 1),
          [(9, "That's $x^2$. Take the square root."), (-3, "Time can't be negative here.")],
          ["$5x^2 = 45$.", "$x^2 = 9$."],
          "$x^2 = 9$ gives $x = \\pm 3$, and time can't be negative, so $3$ seconds.")
    return L


def completing_square() -> Lesson:
    L = Lesson("completing-the-square", "Find the missing corner",
               "Turn any quadratic into a perfect square plus a leftover.")
    L.num("You have one big $x$ by $x$ tile and $6$ strips that are $x$ by $1$. Put $3$ strips on the right and $3$ on the bottom. How many $1$ by $1$ tiles fill the missing corner?",
          9, "(6/2)**2",
          [(6, "The corner is $3$ wide **and** $3$ tall."), (3, "That's one side of the corner."), (36, "The strips split into two groups of $3$, so the corner is $3$ by $3$.")],
          ["How wide is the gap? How tall?", "$3$ by $3$."],
          "$3 \\cdot 3 = 9$. Now it's a full square with side $x + 3$.")
    L.explain("That's **completing the square**. For $x^2 + bx$:\n\n- take **half** of $b$\n- **square** it\n\n$$x^2 + 6x + 9 = (x + 3)^2$$\n\n"
              "Half of $6$ is $3$, and $3^2 = 9$ is the missing corner.")
    L.num("What number completes the square? $x^2 + 10x + {?}$", 25, "(10/2)**2",
          [(100, "Halve it before you square."), (5, "That's half. Now square it."), (10, "Half of $10$ is $5$, then square.")],
          ["Half of $10$.", "$5^2$."],
          "$5^2 = 25$, and $x^2 + 10x + 25 = (x + 5)^2$.")
    L.num("What number completes the square? $x^2 - 14x + {?}$", 49, "(-14/2)**2",
          [(-49, "A negative squared is positive."), (196, "Halve it before you square."), (-7, "That's half. Now square it.")],
          ["Half of $-14$ is $-7$.", "$(-7)^2$."],
          "$(-7)^2 = 49$, and $x^2 - 14x + 49 = (x - 7)^2$.")
    L.explain("To rewrite $x^2 + 6x + 5$, add the $9$ you need and take it away again. That changes nothing:\n\n"
              "$$\\begin{aligned}&x^2 + 6x + 9 - 9 + 5 \\\\ &= (x + 3)^2 - 4\\end{aligned}$$\n\nNow it's in vertex form: the vertex is $(-3, -4)$.")
    L.expr("Write $x^2 + 8x + 10$ in the form $(x + h)^2 + k$.", "(x + 4)**2 - 6", "x**2 + 8*x + 10",
           [("(x + 4)**2 + 10", "You added $16$, so take $16$ away as well."), ("(x + 4)**2 + 26", "Take the $16$ away, don't add it."), ("(x + 8)**2 - 54", "Halve the $8$.")],
           ["Half of $8$ is $4$, and $4^2 = 16$.", "$10 - 16 = -6$."],
           "$(x^2 + 8x + 16) - 16 + 10 = (x + 4)^2 - 6$.", form="vertex")
    L.expr("Write $x^2 - 4x + 9$ in the form $(x - h)^2 + k$.", "(x - 2)**2 + 5", "x**2 - 4*x + 9",
           [("(x + 2)**2 + 5", "Half of $-4$ is $-2$."), ("(x - 2)**2 + 9", "Take away the $4$ you added."), ("(x - 2)**2 + 13", "Take the $4$ away, don't add it.")],
           ["Half of $-4$ is $-2$, and $(-2)^2 = 4$.", "$9 - 4 = 5$."],
           "$(x^2 - 4x + 4) - 4 + 9 = (x - 2)^2 + 5$.", form="vertex")
    L.order("Put the steps for solving $x^2 + 6x + 2 = 0$ in order.",
            ["$x^2 + 6x = -2$", "$x^2 + 6x + 9 = -2 + 9$", "$(x + 3)^2 = 7$", "$x + 3 = \\pm\\sqrt{7}$", "$x = -3 \\pm \\sqrt{7}$"], [3, 0, 4, 2, 1],
            ["Move the plain number across first.", "Add the missing corner to **both** sides."],
            "Move, add the corner to both sides, write the square, take roots, finish.")
    L.num("Solve $x^2 + 4x = 21$ by completing the square. What is the **positive** solution?", 3, root("x**2 + 4*x, 21", 1),
          [(5, "That's $x + 2$. Subtract the $2$."), (-7, "That's the negative one."), (7, "$x + 2 = 5$, so subtract $2$.")],
          ["Add $4$ to both sides: $(x + 2)^2 = 25$.", "$x + 2 = 5$."],
          "$(x + 2)^2 = 25$, so $x + 2 = \\pm 5$: $x = 3$ or $x = -7$.")
    L.expr("Solve $x^2 - 6x + 4 = 0$. Enter the **larger** solution, exactly.", "3 + sqrt(5)", root("x**2 - 6*x + 4, 0", 1),
           [("sqrt(5) - 3", "$x - 3 = \\sqrt{5}$, so add $3$."), ("3 - sqrt(5)", "That's the smaller one."), ("3 + sqrt(13)", "$-4 + 9 = 5$.")],
           ["$x^2 - 6x + 9 = -4 + 9$.", "$(x - 3)^2 = 5$."],
           "$(x - 3)^2 = 5$, so $x = 3 \\pm \\sqrt{5}$. This one doesn't factor, but completing the square doesn't care.")
    L.num("**Transfer.** A shop's daily profit is $-x^2 + 12x - 20$ dollars when a snack costs $x$ dollars. That equals $-(x - 6)^2 + 16$. What price makes the most profit?",
          6, "-12/(2*(-1))",
          [(16, "That's the profit. The question asks for the price."), (-6, "$x - 6$ is $0$ at $x = 6$.")],
          ["It opens down, so the vertex is the highest point.", "When is $(x - 6)^2$ equal to $0$?"],
          "The vertex is $(6, 16)$: a price of $6$ dollars makes the most, $16$ dollars.",
          plot={"f": "-x**2 + 12*x - 20", "tex": "y = -x^2 + 12x - 20", "ask": "vertexX"})
    return L


def quadratic_formula() -> Lesson:
    L = Lesson("quadratic-formula", "One formula for all of them",
               "Solve any quadratic with the formula, and predict how many solutions it has.")
    L.explain("Some quadratics won't factor nicely. Complete the square on $ax^2 + bx + c = 0$ **once**, with letters, and you get a formula that solves every one:\n\n"
              "$$x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}$$\n\nPut in $a$, $b$ and $c$, and out come the solutions.")
    L.match("For $2x^2 - 5x + 1 = 0$, match each letter to its number.",
            [("$a$, with $x^2$", "$2$"), ("$b$, with $x$", "$-5$"), ("$c$, on its own", "$1$")], [2, 0, 1],
            ["Find the number in front of $x^2$ first.", "Keep the sign: it's $-5x$."],
            "$a = 2$, $b = -5$, $c = 1$. The sign belongs to the number.",
            sympy=([f"Poly(2*x**2 - 5*x + 1, x).coeff_monomial({m})" for m in ("x**2", "x", "1")], ["2", "-5", "1"]))
    L.num("Do the part under the root first. For $2x^2 + 7x + 3 = 0$, what is $b^2 - 4ac$?", 25, "7**2 - 4*2*3",
          [(73, "It's **minus** $4ac$."), (37, "$4ac = 4 \\cdot 2 \\cdot 3 = 24$."), (-10, "$7^2$ is $49$.")],
          ["$a = 2$, $b = 7$, $c = 3$.", "$49 - 24$."],
          "$49 - 24 = 25$, a perfect square, so this one comes out neat.")
    L.num("Now finish it: $x = \\frac{-7 \\pm \\sqrt{25}}{4}$. What is the **larger** solution of $2x^2 + 7x + 3 = 0$?", "-1/2", root("2*x**2 + 7*x + 3, 0", 1),
          [(-3, "That's the smaller one, from the minus."), ("1/2", "$-7 + 5 = -2$."), (3, "Use $-b = -7$ on top.")],
          ["$\\sqrt{25} = 5$.", "$\\frac{-7 + 5}{4}$."],
          "$\\frac{-7 + 5}{4} = \\frac{-2}{4} = -\\frac{1}{2}$. The other is $\\frac{-12}{4} = -3$.")
    L.num("Mind the signs. Solve $3x^2 - 4x - 4 = 0$. What is the **positive** solution?", 2, root("3*x**2 - 4*x - 4, 0", 1),
          [("-2/3", "That's the negative one."), ("2/3", "$-b$ is $+4$ here: $\\frac{4 + 8}{6}$."), (4, "Divide by $2a = 6$.")],
          ["$b^2 - 4ac = 16 - 4(3)(-4) = 16 + 48$.", "$\\frac{4 + 8}{6}$."],
          "$16 + 48 = 64$, so $x = \\frac{4 \\pm 8}{6}$: $2$ or $-\\frac{2}{3}$.")
    L.expr("Solve $x^2 + 3x + 1 = 0$. Enter the **larger** solution, exactly.", "(-3 + sqrt(5))/2", root("x**2 + 3*x + 1, 0", 1),
           [("(3 + sqrt(5))/2", "$-b$ is $-3$."), ("-3 + sqrt(5)/2", "The whole top is divided by $2$."), ("(-3 - sqrt(5))/2", "That's the smaller one."), ][:3],
           ["$b^2 - 4ac = 9 - 4 = 5$.", "$\\frac{-3 + \\sqrt{5}}{2}$."],
           "$\\frac{-3 \\pm \\sqrt{5}}{2}$, and the larger one uses the $+$. The $\\sqrt{\\ }$ key is on the f(x) page.")
    L.explain("The part under the root, $b^2 - 4ac$, is the **discriminant**. It tells you how many real solutions there are before you solve:\n\n"
              "- **positive**: two\n- **zero**: one\n- **negative**: none, since you can't take the root of a negative")
    L.num("How many real solutions does $x^2 - 4x + 7 = 0$ have? Here is $y = x^2 - 4x + 7$.", 0, "0",
          [(2, "Does the curve reach the $x$-axis?"), (1, "It would have to touch the $x$-axis.")],
          ["Solutions are where the curve meets the $x$-axis.", "$b^2 - 4ac = 16 - 28 = -12$."],
          "$16 - 28 = -12$ is negative, so there are none. The curve floats above the axis.",
          plot={"f": "x**2 - 4*x + 7", "tex": "y = x^2 - 4x + 7", "ask": "count", "show": True})
    L.mc("Which equation has exactly **one** real solution?",
         [("$x^2 - 6x + 9 = 0$", ""), ("$x^2 - 6x + 8 = 0$", "$36 - 32 = 4$ is positive, so two."), ("$x^2 - 6x + 10 = 0$", "$36 - 40 = -4$ is negative, so none."), ("$x^2 - 9 = 0$", "$x = 3$ and $x = -3$: two.")],
         0, ["You need $b^2 - 4ac = 0$.", "$36 - 4c = 0$."],
         "$36 - 36 = 0$. It's the perfect square $(x - 3)^2 = 0$, so just $x = 3$.")
    L.mc("Which way would you solve $(x - 4)^2 = 10$?",
         [("Take square roots", ""), ("Factor it", "$10$ isn't a perfect square, so it won't factor nicely."), ("Quadratic formula", "That works, but you'd have to expand first. The square is already done for you.")],
         0, ["What's already on the left side?", "One move undoes a square."],
         "$x = 4 \\pm \\sqrt{10}$ in two lines. Pick the shortest road: square roots if it's already a square, factoring if you spot it, the formula for everything else.")
    L.num("**Transfer.** A ball is thrown from a balcony. Its height after $x$ seconds is $-5x^2 + 15x + 20$ metres. When does it hit the ground, in seconds?", 4, root("-5*x**2 + 15*x + 20, 0", 1),
          [(-1, "Time can't be negative here."), (20, "That's the height it's thrown from."), ("3/2", "That's when it's highest.")],
          ["On the ground the height is $0$.", "$b^2 - 4ac = 225 + 400 = 625$, and $\\sqrt{625} = 25$."],
          "$x = \\frac{-15 \\pm 25}{-10}$, so $x = -1$ or $x = 4$. Time can't be negative, so $4$ seconds.")
    return L


LESSONS = [parabolas, vertex_form, square_roots, completing_square, quadratic_formula]


if __name__ == "__main__":
    for make in LESSONS:
        lesson = make()
        write_json(PIPELINE / "drafts" / f"{lesson.skill_id}.json", lesson.to_dict())
        print("wrote", lesson.skill_id, len(lesson.steps), "steps")
