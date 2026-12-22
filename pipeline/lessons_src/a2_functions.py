"""Hand-written lessons for Algebra 2, unit 4 (Functions). Original content.

Run: python pipeline/lessons_src/a2_functions.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402


def function_notation() -> Lesson:
    L = Lesson("function-notation", "Machines with names",
               "Read f(x), find outputs from inputs, and work backwards from an output.")
    L.num("A machine doubles any number, then adds $3$. You drop in a $5$. What comes out?", 13, "2*5 + 3",
          [(16, "Double first, then add $3$."), (10, "Don't forget to add $3$.")],
          ["Double $5$ first.", "$10 + 3$."],
          "$2 \\cdot 5 + 3 = 13$.")
    L.explain("A **function** is a machine: one number in, one number out. Give it a name, like $f$, and write its rule:\n\n"
              "$$f(x) = 2x + 3$$\n\nRead $f(5)$ as \"$f$ **of** $5$\": put $5$ in. It does **not** mean $f$ times $5$.\n\n$$f(5) = 2(5) + 3 = 13$$")
    L.num("$f(x) = 3x - 4$. Find $f(6)$.", 14, "3*6 - 4",
          [(32, "Put $6$ where the $x$ is: $3 \\cdot 6 - 4$."), (6, "Multiply first: $3 \\cdot 6 = 18$."), ("10/3", "That's the input that gives $6$. Here $6$ is the input.")],
          ["Replace $x$ with $6$.", "$3 \\cdot 6 - 4$."],
          "$3 \\cdot 6 - 4 = 18 - 4 = 14$.")
    L.num("$g(x) = x^2 + 1$. Find $g(-3)$.", 10, "(-3)**2 + 1",
          [(-8, "$(-3)^2$ is $+9$. Put brackets around the $-3$."), (-5, "$(-3)^2$ is $9$, not $-6$.")],
          ["Put $-3$ in with brackets: $(-3)^2 + 1$.", "$(-3)^2 = 9$."],
          "$(-3)^2 + 1 = 9 + 1 = 10$.")
    L.num("A graph is a picture of a function: go across to the input, then up to the output. Here is $f(x) = x^2 - 2x$. What is $f(3)$?", 3, "3**2 - 2*3",
          [(9, "Go to $3$ on the $x$-axis, then up to the curve."), (0, "That's $f(2)$. Go to $x = 3$.")],
          ["Find $3$ on the $x$-axis.", "How high is the curve above it?"],
          "Above $x = 3$ the curve is at height $3$, so $f(3) = 3$. Check: $9 - 6 = 3$.",
          plot={"f": "x**2 - 2*x", "tex": "f(x) = x^2 - 2x", "ask": "value", "at": 3, "show": True})
    L.num("Now backwards. $f(x) = 2x + 3$ and $f(x) = 17$. What was the input?", 7, "solve(Eq(2*x + 3, 17), x)",
          [(37, "That's $f(17)$. Here $17$ is the **output**."), (10, "Subtract $3$ before dividing by $2$.")],
          ["The output is $17$, so $2x + 3 = 17$.", "Solve for $x$."],
          "$2x + 3 = 17$, so $2x = 14$ and $x = 7$.", equation="Eq(2*x + 3, 17)")
    L.match("$f(x) = x + 4$ and $g(x) = 4x$. Match each input to what comes out.",
            [("$2$ into $f$", "$6$"), ("$2$ into $g$", "$8$"), ("$-4$ into $f$", "$0$"), ("$-1$ into $g$", "$-4$")],
            [2, 0, 3, 1], ["$f$ adds $4$; $g$ multiplies by $4$.", "$f(-4) = -4 + 4$."],
            "$2 + 4 = 6$, $4 \\cdot 2 = 8$, $-4 + 4 = 0$ and $4 \\cdot (-1) = -4$.",
            sympy=(["2 + 4", "4*2", "-4 + 4", "4*(-1)"], ["6", "8", "0", "-4"]))
    L.explain("The input can be anything, even an expression. **Whatever is in the brackets replaces every $x$:**\n\n"
              "$$\\begin{aligned}f(x) &= 2x + 3 \\\\ f(x + 1) &= 2(x + 1) + 3\\end{aligned}$$\n\nKeep the brackets when you put it in, then tidy up.")
    L.expr("$f(x) = 3x + 2$. Write $f(x + 4)$ in simplest form.", "3*x + 14", "3*(x + 4) + 2",
           [("3*x + 6", "That's $f(x) + 4$. The $x + 4$ goes **inside**, so it gets multiplied by $3$."), ("3*x + 18", "The $2$ is added once, after multiplying.")],
           ["Replace $x$ with $(x + 4)$: $3(x + 4) + 2$.", "$3x + 12 + 2$."],
           "$3(x + 4) + 2 = 3x + 12 + 2 = 3x + 14$.", form="expanded")
    L.num("Two machines in a row: $g(x) = x - 1$ and $f(x) = 5x$. Find $f(g(7))$. Start with the inside.", 30, "5*(7 - 1)",
          [(34, "That's $g(f(7))$: you used $f$ first. The **inside** one goes first."), (35, "Run $7$ through $g$ first.")],
          ["$g(7) = 7 - 1$.", "Then $f$ of that: $5 \\cdot 6$."],
          "$g(7) = 6$, then $f(6) = 5 \\cdot 6 = 30$.")
    L.num("**Transfer.** A taxi costs $C(m) = 4 + 3m$ dollars for $m$ miles. You paid $25$ dollars. How many miles did you ride?", 7, "solve(Eq(4 + 3*m, 25), m)",
          [(79, "That's $C(25)$, the price of $25$ miles. Here $25$ is the price."), (21, "Divide by $3$ too.")],
          ["$25$ is the output: $4 + 3m = 25$.", "$3m = 21$."],
          "$4 + 3m = 25$, so $3m = 21$ and $m = 7$.")
    return L


def domain_range() -> Lesson:
    L = Lesson("domain-range", "What goes in, what comes out",
               "Find the inputs a function allows and the outputs it can reach.")
    L.mc("A photo booth charges $3$ dollars per strip. You can buy at most $5$ strips. Which number **can't** be the number of strips you buy?",
         [("$7$", ""), ("$0$", "You can walk away with none."), ("$5$", "At most $5$ includes $5$."), ("$2$", "Two strips is fine.")],
         0, ["You can buy up to $5$.", "Which number is more than $5$?"],
         "$7$ isn't allowed. A function's inputs can have limits.")
    L.explain("Two words for those limits:\n\n- **Domain**: every input ($x$) that's allowed.\n- **Range**: every output ($y$) that comes out.\n\n"
              "On a graph, squash the curve flat onto an axis and look at its **shadow**. The shadow on the $x$-axis is the domain. The shadow on the $y$-axis is the range.")
    piece = {"f": "x/2 + 1", "tex": "y = \\frac{1}{2}x + 1", "from": -2, "to": 4, "show": True, "hideTex": True}
    L.mc("What is the domain of this graph?",
         [("$-2 \\le x \\le 4$", ""), ("$0 \\le x \\le 3$", "Those are the heights. Look left to right."), ("$-2 \\le x \\le 3$", "$3$ is a height. How far **right** does it go?"), ("$0 \\le x \\le 4$", "It starts further left than $0$.")],
         0, ["Domain is left to right.", "Where does it start on the left? Where does it stop on the right?"],
         "It starts at $x = -2$ and stops at $x = 4$.", plot={**piece, "ask": "domain"})
    L.mc("Same graph. What is its range?",
         [("$0 \\le y \\le 3$", ""), ("$-2 \\le y \\le 4$", "That's the domain. Look bottom to top."), ("$1 \\le y \\le 3$", "$1$ is where it crosses the $y$-axis. It goes lower than that."), ("$0 \\le y \\le 4$", "$4$ is how far right it goes, not how high.")],
         0, ["Range is bottom to top.", "What's the lowest height? The highest?"],
         "The lowest point is at height $0$ and the highest is at height $3$.", plot={**piece, "ask": "range"})
    L.mc("This curve is $y = x^2 - 4$, drawn from $x = -1$ to $x = 3$. What is its range?",
         [("$-4 \\le y \\le 5$", ""), ("$-3 \\le y \\le 5$", "Those are the heights at the **ends**. It dips lower in between."), ("$-1 \\le y \\le 3$", "That's the domain."), ("$-4 \\le y \\le 3$", "$3$ is an $x$. How high does it get?")],
         0, ["Don't just check the ends.", "The lowest point is at $x = 0$."],
         "It dips to $-4$ at $x = 0$ and climbs to $3^2 - 4 = 5$. The lowest point isn't always at an end.",
         plot={"f": "x**2 - 4", "tex": "y = x^2 - 4", "from": -1, "to": 3, "ask": "range", "show": True})
    L.explain("With no graph, start with **every** number and throw out what breaks. Two things break:\n\n"
              "- dividing by $0$\n- the square root of a negative\n\nFor $\\frac{1}{x - 5}$, throw out $x = 5$. For $\\sqrt{x - 5}$, keep only $x - 5 \\ge 0$.")
    L.num("Which one number is **not** in the domain of $f(x) = \\frac{12}{x - 3}$?", 3, "solve(Eq(x - 3, 0), x)",
          [(0, "$\\frac{12}{0 - 3} = -4$, which is fine. When is the **bottom** $0$?"), (-3, "$-3 - 3 = -6$, not $0$."), (12, "Only the bottom can break it.")],
          ["Dividing by $0$ breaks it.", "When is $x - 3 = 0$?"],
          "At $x = 3$ the bottom is $0$. Every other number works.", equation="Eq(x - 3, 0)")
    L.number_line("Show the domain of $f(x) = \\sqrt{x + 2}$.", "x >= -2", "x + 2 >= 0", -6, 6,
                  ["What's under the root can't be negative.", "$x + 2 \\ge 0$."],
                  "$x + 2 \\ge 0$ means $x \\ge -2$. At $-2$ itself you get $\\sqrt{0} = 0$, which is fine, so the dot is filled.")
    L.number_line("Show the **range** of $y = x^2 + 1$.", "y >= 1", "y - 1 >= 0", -3, 7,
                  ["What's the smallest $x^2$ can be?", "$x^2 \\ge 0$, so $x^2 + 1 \\ge 1$."],
                  "$x^2$ is never below $0$, so $y$ is never below $1$. It can be as big as you like.", variable="y")
    L.tf("True or false: the domain of $f(x) = x^2 + 5x$ is every number.", True,
         "Right. Nothing here can break.", "What would break it? There's no dividing and no square root.",
         ["Is there a fraction with $x$ on the bottom?", "Is there a square root?"],
         "Adding and multiplying always work, so any number can go in.")
    L.mc("**Transfer.** A ball is thrown and its height after $t$ seconds is $h = 20t - 5t^2$. It lands at $t = 4$. Which domain makes sense?",
         [("$0 \\le t \\le 4$", ""), ("every number", "Before $0$ it hasn't been thrown. After $4$ it's on the ground."), ("$0 \\le t \\le 20$", "It lands at $t = 4$."), ("$t \\ge 0$", "After $t = 4$ the rule gives negative heights, underground.")],
         0, ["When does the throw start?", "When does it end?"],
         "The rule works for any number, but the ball is only in the air from $0$ to $4$ seconds. Real situations cut the domain down.")
    return L


def function_shifts() -> Lesson:
    L = Lesson("function-shifts", "Slide the graph",
               "Move and stretch a graph by changing its equation.")
    V = {"x": [-5, 5], "y": [-4, 8]}
    L.slider("Here's $y = x^2$ with a number added. Slide $k$ until the curve passes through the ring.",
             "x**2 + k", "y = x^2 + {k}", [("k", -3, 5, 1, 0)], {"k": 3}, [(0, 3)], V,
             ["Watch what $k$ does to the whole curve.", "The bottom of the curve is at height $k$."],
             "Adding $3$ lifts every point up $3$.")
    L.explain("Adding **outside** changes the output, so the graph moves **up or down**:\n\n$$y = f(x) + 3$$\n\nis the graph of $f$ moved up $3$. "
              "Subtracting moves it down. It works for any graph, not just curves.")
    L.expr("The solid curve is $y = x^2$ moved. What's its equation? $y = $ ?", "x**2 - 2", "x**2 - 2",
           [("x**2 + 2", "Down means subtract."), ("(x - 2)**2", "That moves it sideways.")],
           ["How did the lowest point move?", "Down $2$."],
           "Every point dropped $2$, so $y = x^2 - 2$.",
           plot={"f": "x**2 - 2", "tex": "y = x^2 - 2", "base": "x**2", "baseTex": "y = x^2", "by": [0, -2], "ask": "moved", "show": True, "hideTex": True})
    L.slider("Now the number is **inside** the bracket. Slide $h$ until the curve touches the ring.",
             "(x - h)**2", "y = (x - {h})^2", [("h", 0, 4, 1, 0)], {"h": 3}, [(3, 0), (1, 4)], V,
             ["The curve should touch the axis at $3$.", "Try a few values. Which way does it go?"],
             "$(x - 3)^2$ is $0$ when $x = 3$, so the bottom sits at $x = 3$. Minus $3$ inside moves it **right** $3$.")
    L.explain("Inside changes feel backwards:\n\n- $f(x - 3)$ moves **right** $3$\n- $f(x + 3)$ moves **left** $3$\n\n"
              "Why? The curve's bottom is where the bracket is $0$. For $(x - 3)$, that's at $x = 3$.")
    L.mc("Which way does $y = (x + 5)^2$ move from $y = x^2$?",
         [("Left $5$", ""), ("Right $5$", "Where is $x + 5$ equal to $0$?"), ("Up $5$", "That would be added outside."), ("Down $5$", "That would be subtracted outside.")],
         0, ["It's inside, so it's sideways.", "$x + 5 = 0$ at $x = -5$."],
         "The bracket is $0$ at $x = -5$, so the bottom moved to $-5$: left $5$.")
    L.match("Match each equation to how it moves $y = x^2$.",
            [("$y = x^2 + 4$", "up $4$"), ("$y = x^2 - 4$", "down $4$"), ("$y = (x + 4)^2$", "left $4$"), ("$y = (x - 4)^2$", "right $4$")],
            [3, 1, 0, 2], ["Outside: up and down.", "Inside: sideways, and backwards."],
            "Outside goes the way you'd expect. Inside goes the other way.",
            # the equation, and x^2 moved (right, up) that way
            sympy=(["x**2 + 4", "x**2 - 4", "(x + 4)**2", "(x - 4)**2"], ["(x - 0)**2 + 4", "(x - 0)**2 + (-4)", "(x - (-4))**2 + 0", "(x - 4)**2 + 0"]))
    L.expr("The solid curve is $y = x^2$ moved two ways. What's its equation? $y = $ ?", "(x - 2)**2 + 1", "(x - 2)**2 + 1",
           [("(x + 2)**2 + 1", "Right $2$ is $(x - 2)$."), ("(x - 1)**2 + 2", "Right $2$, up $1$. Check which is which."), ("(x - 2)**2 - 1", "It went up, so add.")],
           ["The lowest point went from $(0, 0)$ to $(2, 1)$.", "Right $2$ goes inside. Up $1$ goes outside."],
           "Right $2$ is $(x - 2)$ inside, up $1$ is $+ 1$ outside.",
           plot={"f": "(x - 2)**2 + 1", "tex": "y = (x - 2)^2 + 1", "base": "x**2", "baseTex": "y = x^2", "by": [2, 1], "ask": "moved", "show": True, "hideTex": True})
    L.slider("**Multiplying** stretches. Slide $a$ until the curve passes through both rings.",
             "a*x**2", "y = {a}x^2", [("a", -3, 3, 1, 1)], {"a": -2}, [(1, -2), (-1, -2)], {"x": [-5, 5], "y": [-8, 6]},
             ["Try negative values. What happens?", "At $x = 1$ the height is just $a$."],
             "A bigger number makes it steeper, and a minus flips it upside down.")
    L.plot_points("The graph of $f$ goes through $(2, 1)$. Tap where that point lands on $y = f(x - 1) + 3$.", [(3, 4)], "solve([x - 1 - 2, y - 3 - 1], [x, y])", {"x": [-3, 6], "y": [-2, 6]},
                  ["Inside: right $1$. Outside: up $3$.", "$2 + 1$ and $1 + 3$."], "Right $1$ and up $3$: $(2 + 1, 1 + 3) = (3, 4)$.")
    L.mc("**Transfer.** $T(h)$ is the temperature $h$ hours after midnight. Tomorrow will be exactly the same, but $4$ degrees warmer. Which rule gives tomorrow?",
         [("$T(h) + 4$", ""), ("$T(h + 4)$", "That's the same temperatures, $4$ hours earlier."), ("$4T(h)$", "That's four times as warm."), ("$T(h - 4)$", "That's the same temperatures, $4$ hours later.")],
         0, ["Does the time change, or the temperature?", "The temperature is the output, so change the outside."],
         "The output goes up by $4$, so add $4$ outside.")
    return L


def inverse_functions() -> Lesson:
    L = Lesson("inverse-functions", "Run it backwards",
               "Find the function that undoes another one.")
    L.num("A machine triples a number, then adds $2$. Out comes $20$. What went in?", 6, "(20 - 2)/3",
          [(62, "That's running it forwards. Go backwards."), ("14/3", "Undo the **last** step first: take away the $2$ before dividing.")],
          ["Undo the adding first.", "$20 - 2 = 18$, then divide by $3$."],
          "$20 - 2 = 18$ and $18 \\div 3 = 6$.")
    L.explain("The function that runs $f$ backwards is its **inverse**, written $f^{-1}$.\n\nIf $f(6) = 20$, then $f^{-1}(20) = 6$. Inputs and outputs trade places.\n\n"
              "Careful: that small $-1$ is a **name**, not a power. $f^{-1}$ isn't $\\frac{1}{f}$.")
    L.num("$f(4) = 11$. What is $f^{-1}(11)$?", 4, "4",
          [(11, "The inverse gives back the input."), ("1/11", "$f^{-1}$ means the inverse, not one over.")],
          ["$f$ turns $4$ into $11$.", "The inverse turns $11$ back into..."],
          "$f$ sends $4$ to $11$, so $f^{-1}$ sends $11$ back to $4$.")
    L.order("$f$ says: multiply by $5$, then subtract $1$. Put the steps for undoing $f$ in order.",
            ["Take the output", "Add $1$", "Divide by $5$", "That's the original input"], [2, 0, 3, 1],
            ["Undo the last step first, like taking off shoes before socks.", "The last thing $f$ did was subtract $1$."],
            "Shoes go on last, so they come off first. Undo the subtracting, then the multiplying.")
    L.explain("To find the rule: **swap** $x$ and $y$, then solve for $y$.\n\n"
              "$$\\begin{aligned}y &= 3x + 2 \\\\ x &= 3y + 2 \\\\ x - 2 &= 3y \\\\ y &= \\frac{x - 2}{3}\\end{aligned}$$\n\nSo $f^{-1}(x) = \\frac{x - 2}{3}$.")
    L.expr("$f(x) = x + 9$. Find $f^{-1}(x)$.", "x - 9", "solve(Eq(x, y + 9), y)",
           [("-x - 9", "Undo adding $9$. The $x$ stays positive."), ("1/(x + 9)", "The $-1$ means inverse, not one over.")],
           ["$f$ adds $9$.", "What undoes adding $9$?"],
           "Subtracting $9$ undoes adding $9$.")
    L.expr("$f(x) = 2x - 5$. Find $f^{-1}(x)$.", "(x + 5)/2", "solve(Eq(x, 2*y - 5), y)",
           [("x/2 + 5", "Add $5$ first, then divide **all** of it by $2$."), ("(x - 5)/2", "Undo subtracting $5$ by adding."), ("2*x + 5", "Undo multiplying by $2$ by dividing.")],
           ["Swap: $x = 2y - 5$.", "Add $5$, then divide by $2$."],
           "$x = 2y - 5$, so $x + 5 = 2y$ and $y = \\frac{x + 5}{2}$.")
    L.expr("$f(x) = \\frac{x}{4} + 1$. Find $f^{-1}(x)$.", "4*(x - 1)", "solve(Eq(x, y/4 + 1), y)",
           [("4*x - 1", "Subtract $1$ first, then multiply all of it by $4$."), ("(x - 1)/4", "Undo dividing by $4$ by multiplying.")],
           ["Swap: $x = \\frac{y}{4} + 1$.", "Subtract $1$, then multiply by $4$."],
           "$x - 1 = \\frac{y}{4}$, so $y = 4(x - 1)$.")
    L.plot_line("Swapping $x$ and $y$ flips the graph over the dashed line $y = x$. The line $y = 2x - 4$ goes through $(2, 0)$ and $(3, 2)$. Draw its inverse.",
                "x/2 + 2", "interpolate([(0, 2), (2, 3)], x)", {"x": [-5, 5], "y": [-5, 5]},
                ["Swap the coordinates: $(0, 2)$ and $(2, 3)$.", "Put the two dots on those points."],
                "$(2, 0)$ becomes $(0, 2)$ and $(3, 2)$ becomes $(2, 3)$. That's $y = \\frac{1}{2}x + 2$, a mirror image.",
                lines=[{"sympy": "2*x - 4", "tex": "y = 2x - 4"}, {"sympy": "x", "tex": "y = x"}])
    L.tf("True or false: if $f(x) = 6x$ and $g(x) = \\frac{x}{6}$, then $g$ is the inverse of $f$.", True,
         "Right. Whatever goes in comes back out.", "Try a number: $f(2) = 12$. What does $g$ do to $12$?",
         ["Test it: put $2$ into $f$, then put the result into $g$.", "$f(2) = 12$ and $g(12) = 2$."],
         "That's the check for any inverse: do one, then the other, and you should be back where you started.")
    L.expr("**Transfer.** To turn Celsius into Fahrenheit: $F = \\frac{9}{5}x + 32$. Write the rule that turns a Fahrenheit temperature $x$ back into Celsius.",
           "5*(x - 32)/9", "solve(Eq(x, 9*y/5 + 32), y)",
           [("5*x/9 - 32", "Subtract the $32$ **first**, then multiply."), ("9*(x - 32)/5", "Undo multiplying by $\\frac{9}{5}$: multiply by $\\frac{5}{9}$.")],
           ["Undo the $+ 32$ first.", "Then multiply by $\\frac{5}{9}$."],
           "$\\frac{5}{9}(x - 32)$. Check: $212$ gives $\\frac{5}{9} \\cdot 180 = 100$, boiling water.")
    return L


LESSONS = [function_notation, domain_range, function_shifts, inverse_functions]


if __name__ == "__main__":
    for make in LESSONS:
        lesson = make()
        write_json(PIPELINE / "drafts" / f"{lesson.skill_id}.json", lesson.to_dict())
        print("wrote", lesson.skill_id, len(lesson.steps), "steps")
