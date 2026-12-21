"""Hand-written lessons for Unit 5 (Graphing Lines). Original content.

Run: python pipeline/lessons_src/unit5.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402


def coordinate_plane() -> Lesson:
    L = Lesson("coordinate-plane", "Two numbers, one spot",
               "Locate and describe points with coordinates (x, y) in all four quadrants.")
    L.mc("A treasure map says: walk $3$ steps east, then $2$ steps north. If east is $x$ and north is $y$, where is the treasure?",
         [("$(3, 2)$", ""), ("$(2, 3)$", "The east steps ($x$) come first."),
          ("$(-3, 2)$", "East is the positive $x$ direction."), ("$(3, -2)$", "North is the positive $y$ direction.")],
         0, ["Write it as $(x, y)$: east first, north second.", "$x = 3$, $y = 2$."],
         "East $3$ gives $x = 3$, north $2$ gives $y = 2$: the point $(3, 2)$.")
    L.explain("A point is written $(x, y)$: **across first, then up or down**.\n\n"
              "- $x$ is positive to the right of the origin, negative to the left.\n"
              "- $y$ is positive above, negative below.\n\nThe origin is $(0, 0)$.")
    L.mc("Where is $(-4, 1)$?",
         [("$4$ left, $1$ up", ""), ("$4$ right, $1$ up", "$x = -4$ is negative, so go left."),
          ("$1$ left, $4$ up", "The first number is across, the second is up."),
          ("$4$ left, $1$ down", "$y = 1$ is positive, so go up.")],
         0, ["The first number says left or right.", "Negative $x$ means left."],
         "$x = -4$: four to the left. $y = 1$: one up.")
    L.plot_points("Plot the point $(-3, 2)$.", [(-3, 2)], "(-3, 2)",
                  {"x": [-5, 5], "y": [-5, 5]},
                  ["Start at the origin. $x = -3$: which way across?", "Three left, then two up."],
                  "From the origin go $3$ left (negative $x$), then $2$ up (positive $y$).")
    L.mc("Which quadrant is $(2, -5)$ in? (Quadrant I is top right; they go anticlockwise.)",
         [("IV", ""), ("I", "$y = -5$ is below the $x$-axis."), ("II", "II is top left: negative $x$, positive $y$."),
          ("III", "III is bottom left: both negative. Here $x$ is positive.")],
         0, ["Right or left? Up or down?", "Right and down is bottom right."],
         "Positive $x$ (right), negative $y$ (down): bottom right, quadrant IV.")
    L.num("What is the $y$-coordinate of every point on the $x$-axis?", 0, "0",
          [(1, "The $x$-axis is the horizontal line through the origin, at height $0$."),
           (-1, "Points on the $x$-axis are neither above nor below it.")],
          ["The $x$-axis passes through $(0, 0)$.", "How high is it?"],
          "Every point on the $x$-axis has height $0$, like $(5, 0)$ and $(-2, 0)$.")
    L.num("You move from $(1, 3)$ to $(1, -4)$. How many units did you move?", 7, "3 - (-4)",
          [(1, "From $3$ down to $0$ is $3$ units, then $4$ more."), (-7, "Distance is never negative.")],
          ["Only $y$ changed.", "From $3$ down to $-4$."],
          "$3 - (-4) = 7$ units, straight down.")
    L.mc("**Transfer.** A city grid puts City Hall at $(0, 0)$. The library is at $(-3, -2)$. Which direction is it from City Hall?",
         [("West and south", ""), ("East and north", "Both coordinates are negative."),
          ("West and north", "$y = -2$ means south."), ("East and south", "$x = -3$ means west.")],
         0, ["Negative $x$ is left (west).", "Negative $y$ is down (south)."],
         "$-3$ across means west, $-2$ up means south: south-west.")
    L.num("**Transfer.** A rectangle has corners $(0, 0)$, $(5, 0)$, $(5, 3)$ and $(0, 3)$. What is its area?", 15, "5*3",
          [(16, "Perimeter adds sides; area multiplies them."), (8, "Multiply width by height.")],
          ["Width: from $x = 0$ to $5$.", "Height: from $y = 0$ to $3$."],
          "Width $5$, height $3$: area $15$.")
    return L


def graph_by_points() -> Lesson:
    L = Lesson("graph-by-points", "Make a table, draw a line",
               "Graph a line by computing points from its equation.")
    L.num("For $y = 2x + 1$, what is $y$ when $x = 3$?", 7, "2*3 + 1",
          [(9, "Multiply first: $2 \\times 3 = 6$, then add $1$."), (6, "Don't forget the $+1$.")],
          ["Replace $x$ with $3$.", "$2(3) + 1$."],
          "$y = 2(3) + 1 = 7$, so $(3, 7)$ is on the line.")
    L.explain("An equation like $y = 2x + 1$ is a rule: pick an $x$, the rule gives $y$. Each pair $(x, y)$ is a point.\n\n"
              "| $x$ | $0$ | $1$ | $2$ |\n|---|---|---|---|\n| $y$ | $1$ | $3$ | $5$ |\n\n"
              "Plot two or three of these points and join them with a straight line.")
    L.plot_line("Draw $y = 2x + 1$ using points from the table.", "2*x + 1",
                "interpolate([(0, 1), (1, 3)], x)", {"x": [-4, 4], "y": [-5, 7]},
                ["The table gives $(0, 1)$ and $(1, 3)$.", "Put one dot on each of those points."],
                "Any two points from the table fix the line, for example $(0, 1)$ and $(1, 3)$.")
    L.num("For $y = 2x + 1$, what is $y$ when $x = -2$?", -3, "2*(-2) + 1",
          [(-5, "$2(-2) = -4$, then $-4 + 1$."), (5, "$2 \\times (-2)$ is negative.")],
          ["$2 \\times (-2) = -4$.", "$-4 + 1 = ?$"],
          "$y = -4 + 1 = -3$: the point $(-2, -3)$.")
    L.mc("Which point is on the line $y = 3x - 2$?",
         [("$(2, 4)$", ""), ("$(4, 2)$", "Put $x = 4$: $y = 10$."), ("$(0, 2)$", "At $x = 0$, $y = -2$."),
          ("$(1, 3)$", "At $x = 1$, $y = 1$.")],
         0, ["Test each point in the rule.", "$x = 2$: $3(2) - 2 = 4$."],
         "$3(2) - 2 = 4$, so $(2, 4)$ fits.")
    L.tf("True or false: $(1, 5)$ is on the line $y = -x + 6$.", True,
         "Right: $-1 + 6 = 5$.", "Check: $-(1) + 6 = 5$. It works.",
         ["Put $x = 1$ in.", "$-1 + 6 = ?$"],
         "$y = -1 + 6 = 5$, matching the point.")
    L.num("For $y = \\frac{1}{2}x + 3$, what is $y$ when $x = 4$?", 5, "Rational(1,2)*4 + 3",
          [(11, "Half of $4$ is $2$, not $8$."), (2, "Don't forget the $+3$.")],
          ["$\\frac{1}{2} \\times 4 = 2$.", "$2 + 3 = ?$"],
          "$y = 2 + 3 = 5$. Picking even $x$ keeps the fractions away.")
    L.num("**Transfer.** A candle is $20$ cm tall and burns $2$ cm per hour: $h = 20 - 2t$. How tall is it after $6$ hours?",
          8, "20 - 2*6", [(108, "Multiply first: $2 \\times 6 = 12$."), (12, "That's how much burned. What's left?")],
          ["$2 \\times 6 = 12$ cm burned.", "$20 - 12 = ?$"],
          "$h = 20 - 12 = 8$ cm.")
    L.num("**Transfer.** Same candle, $h = 20 - 2t$. After how many hours is it gone ($h = 0$)?", 10, "20/2",
          [(20, "It loses $2$ cm each hour."), (18, "Solve $20 - 2t = 0$.")],
          ["$2t = 20$.", "$t = 10$."],
          "$20 - 2t = 0 \\Rightarrow t = 10$ hours.", equation="20 - 2*x")
    return L


def intercepts() -> Lesson:
    L = Lesson("intercepts", "Where the line crosses",
               "Find the x- and y-intercepts of a line from its equation.")
    L.num("A water tank holds $60$ L and drains $5$ L per minute: $V = 60 - 5t$. After how many minutes is it empty?",
          12, "60/5", [(55, "It drains $5$ L **per minute**, so divide."), (300, "Divide $60$ by $5$.")],
          ["Set $V = 0$.", "$5t = 60$."],
          "$60 - 5t = 0 \\Rightarrow t = 12$ minutes. That's where the graph hits the $t$-axis.", equation="60 - 5*x")
    L.explain("The **$y$-intercept** is where a line crosses the $y$-axis. There $x = 0$.\n\n"
              "The **$x$-intercept** is where it crosses the $x$-axis. There $y = 0$.\n\n"
              "So: set $x = 0$ to find the $y$-intercept, and $y = 0$ to find the $x$-intercept.")
    L.num("What is the $y$-intercept of $y = 4x - 8$? (Give the $y$-value.)", -8, "4*0 - 8",
          [(8, "At $x = 0$, $y = 4(0) - 8$."), (2, "That's the $x$-intercept. Set $x = 0$ instead.")],
          ["Set $x = 0$.", "$4(0) - 8 = ?$"],
          "$y = -8$: the line crosses at $(0, -8)$.")
    L.num("What is the $x$-intercept of $y = 4x - 8$? (Give the $x$-value.)", 2, "8/4",
          [(-8, "That's the $y$-intercept. Set $y = 0$."), (-2, "$4x = 8$, so $x$ is positive.")],
          ["Set $y = 0$: $0 = 4x - 8$.", "$4x = 8$."],
          "$4x = 8 \\Rightarrow x = 2$: the point $(2, 0)$.", equation="4*x - 8")
    L.num("For $2x + 3y = 12$, what is the $x$-intercept?", 6, "12/2",
          [(4, "That's the $y$-intercept. Set $y = 0$ for the $x$-intercept."), (12, "Divide by $2$.")],
          ["Set $y = 0$: $2x = 12$.", "$x = 6$."],
          "$2x = 12 \\Rightarrow x = 6$: $(6, 0)$.", equation="2*x - 12")
    L.num("For $2x + 3y = 12$, what is the $y$-intercept?", 4, "12/3",
          [(6, "That's the $x$-intercept. Set $x = 0$."), (12, "Divide by $3$.")],
          ["Set $x = 0$: $3y = 12$.", "$y = 4$."],
          "$3y = 12 \\Rightarrow y = 4$: $(0, 4)$. Plot $(6, 0)$ and $(0, 4)$ and join them.", equation="3*x - 12")
    L.mc("**Transfer.** A phone has $80\\%$ battery and loses $4\\%$ per hour: $b = 80 - 4t$. What does the $t$-intercept mean?",
         [("When the battery runs out", ""), ("The starting charge", "That's the $b$-intercept, at $t = 0$."),
          ("How fast it drains", "That's the $4$, the rate."), ("When it's fully charged", "The battery only goes down here.")],
         0, ["At the $t$-intercept, $b = 0$.", "Battery $= 0$ means..."],
         "At the $t$-intercept, $b = 0$: the battery is empty, after $20$ hours.")
    L.num("**Transfer.** For $b = 80 - 4t$, after how many hours is the battery empty?", 20, "80/4",
          [(76, "It drops $4$ per hour; divide $80$ by $4$."), (320, "Divide, don't multiply.")],
          ["Set $b = 0$: $4t = 80$.", "$t = 20$."],
          "$80 - 4t = 0 \\Rightarrow t = 20$ hours: the $t$-intercept is $(20, 0)$.", equation="80 - 4*x")
    return L


def slope() -> Lesson:
    L = Lesson("slope", "Rise over run",
               "Find the slope of a line from two points and describe what it means.")
    L.num("A ramp rises $3$ m over a horizontal distance of $12$ m. How much does it rise per metre across? (Give a fraction or decimal.)",
          "1/4", "Rational(3,12)", [(4, "That's run over rise. Rise divided by run."), (36, "Divide, don't multiply.")],
          ["Rise $\\div$ run.", "$3 \\div 12$."],
          "$\\frac{3}{12} = \\frac{1}{4}$: it rises $0.25$ m for every metre across.")
    L.explain("**Slope** measures steepness: how much $y$ changes for each step in $x$.\n\n"
              "$$m = \\frac{\\text{rise}}{\\text{run}} = \\frac{y_2 - y_1}{x_2 - x_1}$$\n\n"
              "Positive slope goes up to the right, negative goes down, zero is flat.")
    L.num("Find the slope through $(1, 2)$ and $(3, 8)$.", 3, "(8 - 2)/(3 - 1)",
          [("1/3", "Rise over run: $\\frac{6}{2}$, not $\\frac{2}{6}$."), (6, "That's the rise. Divide by the run, $2$.")],
          ["Rise: $8 - 2 = 6$. Run: $3 - 1 = 2$.", "$6 \\div 2$."],
          "$m = \\frac{8 - 2}{3 - 1} = \\frac{6}{2} = 3$.")
    L.num("Find the slope through $(-2, 5)$ and $(2, -3)$.", -2, "(-3 - 5)/(2 - (-2))",
          [(2, "$y$ went down from $5$ to $-3$, so the slope is negative."), (-8, "That's the rise. The run is $4$.")],
          ["Rise: $-3 - 5 = -8$.", "Run: $2 - (-2) = 4$."],
          "$m = \\frac{-8}{4} = -2$: the line falls $2$ for every $1$ across.")
    L.mc("What is the slope of the line through $(1, 4)$ and $(6, 4)$?",
         [("$0$", ""), ("Undefined", "That's a vertical line, where the run is $0$. Here the rise is $0$."),
          ("$1$", "The $y$-values are equal, so there's no rise."), ("$4$", "Compute $\\frac{4 - 4}{6 - 1}$.")],
         0, ["Rise: $4 - 4$.", "$\\frac{0}{5} = ?$"],
         "$\\frac{0}{5} = 0$: a flat, horizontal line.")
    L.tf("True or false: the order you pick the points in doesn't change the slope.", True,
         "Right: swapping both points flips the sign of the top and bottom, which cancels.",
         "Try $(1, 2), (3, 8)$ backwards: $\\frac{2 - 8}{1 - 3} = \\frac{-6}{-2} = 3$.",
         ["Swap the points and recompute.", "Both top and bottom change sign."],
         "$\\frac{y_1 - y_2}{x_1 - x_2} = \\frac{y_2 - y_1}{x_2 - x_1}$. Just use the same order on top and bottom.")
    L.num("**Transfer.** A plant was $4$ cm tall on day $2$ and $13$ cm on day $5$. What is its growth rate in cm per day?",
          3, "(13 - 4)/(5 - 2)", [(9, "That's the total growth. Divide by $3$ days."), ("1/3", "cm per day: rise over run.")],
          ["Growth: $13 - 4 = 9$.", "Days: $5 - 2 = 3$."],
          "$\\frac{9}{3} = 3$ cm per day. The slope is the rate.")
    L.num("Find the slope through $(0, 6)$ and $(3, 0)$.", -2, "(0 - 6)/(3 - 0)",
          [(2, "The line falls from $6$ to $0$, so the slope is negative."), ("-1/2", "Rise over run: $\\frac{-6}{3}$.")],
          ["Rise: $0 - 6 = -6$.", "Run: $3 - 0 = 3$."],
          "$m = \\frac{-6}{3} = -2$.")
    return L


def slope_intercept_form() -> Lesson:
    L = Lesson("slope-intercept-form", "y = mx + b",
               "Read slope and y-intercept from y = mx + b and write equations in that form.")
    L.num("A taxi charges $3$ dollars plus $2$ dollars per km: $y = 2x + 3$. How much is the fare for $0$ km?",
          3, "2*0 + 3", [(5, "At $0$ km you don't pay any per-km charge."), (2, "That's per km.")],
          ["Set $x = 0$.", "$2(0) + 3$."],
          "$y = 3$: the start fee is the $y$-intercept.")
    L.explain("In $y = mx + b$:\n\n- $m$ is the **slope**: the change in $y$ for each $+1$ in $x$.\n- $b$ is the **$y$-intercept**: where the line crosses the $y$-axis.\n\n"
              "For $y = 2x + 3$: start at $(0, 3)$ and go up $2$ for every $1$ across.")
    L.slider("Set $m$ and $b$ so the line goes through both rings.", "m*x + b", "y = {m}x + {b}",
             [("m", -4, 4, 1, 1), ("b", -5, 5, 1, 0)], {"m": 2, "b": -1}, [(0, -1), (2, 3)],
             {"x": [-5, 5], "y": [-6, 6]},
             ["The ring on the $y$-axis is at $(0, -1)$: that fixes $b$.", "From $(0, -1)$ to $(2, 3)$: up $4$ over $2$ across."],
             "$b = -1$ (the $y$-axis crossing) and $m = \\frac{4}{2} = 2$, so $y = 2x - 1$.")
    L.num("What is the slope of $y = -4x + 7$?", -4, "-4",
          [(7, "$7$ is the $y$-intercept $b$."), (4, "Keep the sign: $-4x$.")],
          ["Match to $y = mx + b$.", "$m$ is the number in front of $x$."],
          "$m = -4$, $b = 7$.")
    L.num("What is the $y$-intercept of $y = \\frac{1}{3}x - 5$?", -5, "-5",
          [(5, "Keep the sign: $-5$."), ("1/3", "That's the slope.")],
          ["$b$ is the constant term.", "Include its sign."],
          "$b = -5$: the line crosses at $(0, -5)$.")
    L.expr("Write the line with slope $3$ and $y$-intercept $-2$. Type the right side of $y = \\ldots$",
           "3*x - 2", "3*x - 2",
           [("-2*x + 3", "Slope goes with $x$: $mx$. The intercept is the constant."),
            ("3*x + 2", "The intercept is $-2$.")],
           ["$y = mx + b$ with $m = 3$, $b = -2$.", "$3x + (-2)$."],
           "$y = 3x - 2$.")
    L.expr("Rewrite $2x + y = 6$ in slope-intercept form. Type the right side of $y = \\ldots$",
           "-2*x + 6", "6 - 2*x",
           [("2*x + 6", "Subtract $2x$ from both sides: the $2x$ becomes $-2x$."),
            ("-2*x - 6", "Only the $2x$ moves; the $6$ stays positive.")],
           ["Get $y$ alone: subtract $2x$.", "$y = -2x + 6$."],
           "$y = -2x + 6$: slope $-2$, intercept $6$.")
    L.expr("**Transfer.** A gym costs $25$ dollars to join and $10$ dollars a month. Write the cost after $x$ months. Type the right side of $y = \\ldots$",
           "10*x + 25", "10*x + 25",
           [("25*x + 10", "The monthly charge is the rate: it goes with $x$."),
            ("35*x", "The joining fee is paid once.")],
           ["Rate per month: $m = 10$.", "One-time fee: $b = 25$."],
           "$y = 10x + 25$.")
    L.num("**Transfer.** Using $y = 10x + 25$, what does a year ($12$ months) of the gym cost?", 145, "10*12 + 25",
          [(120, "Add the $25$ joining fee."), (420, "Multiply only the monthly part: $10 \\times 12$.")],
          ["$10 \\times 12 = 120$.", "$120 + 25$."],
          "$10(12) + 25 = 145$ dollars.")
    return L


def point_slope_form() -> Lesson:
    L = Lesson("point-slope-form", "From a point and a slope",
               "Write the equation of a line through a given point with a given slope.")
    L.num("A line has slope $2$ and passes through $(3, 5)$. What is $y$ when $x = 4$?", 7, "5 + 2",
          [(9, "Moving $1$ to the right adds the slope once: $5 + 2$."), (6, "The slope is $2$, so add $2$.")],
          ["From $x = 3$ to $x = 4$ is one step right.", "One step right raises $y$ by the slope."],
          "One step right adds $2$: $y = 7$.")
    L.explain("**Point-slope form**: a line through $(x_1, y_1)$ with slope $m$ is\n\n$$y - y_1 = m(x - x_1)$$\n\n"
              "Through $(3, 5)$ with slope $2$: $y - 5 = 2(x - 3)$. Expand to get $y = 2x - 1$.")
    L.mc("Which is the line through $(2, -1)$ with slope $4$?",
         [("$y + 1 = 4(x - 2)$", ""), ("$y - 1 = 4(x - 2)$", "$y_1 = -1$, so $y - (-1) = y + 1$."),
          ("$y + 1 = 4(x + 2)$", "$x_1 = 2$, so it's $x - 2$."), ("$y - 2 = 4(x + 1)$", "The $x$ and $y$ values are swapped.")],
         0, ["$y - y_1 = m(x - x_1)$ with $x_1 = 2$, $y_1 = -1$.", "$y - (-1) = y + 1$."],
         "$y - (-1) = 4(x - 2)$, which is $y + 1 = 4(x - 2)$.")
    L.expr("Write the line through $(1, 4)$ with slope $3$ in slope-intercept form. Type the right side of $y = \\ldots$",
           "3*x + 1", "4 + 3*(x - 1)",
           [("3*x + 4", "The line passes through $(1, 4)$, not $(0, 4)$. Use $y - 4 = 3(x - 1)$."),
            ("3*x - 1", "$y = 3x - 3 + 4$.")],
           ["$y - 4 = 3(x - 1)$.", "$y = 3x - 3 + 4$."],
           "$y - 4 = 3x - 3$, so $y = 3x + 1$. Check: $3(1) + 1 = 4$.")
    L.expr("Write the line through $(2, 3)$ and $(4, 7)$. Type the right side of $y = \\ldots$",
           "2*x - 1", "3 + 2*(x - 2)",
           [("2*x + 3", "Use the point: $y - 3 = 2(x - 2)$, then expand."),
            ("4*x - 5", "Slope: $\\frac{7 - 3}{4 - 2} = 2$.")],
           ["Slope: $\\frac{7 - 3}{4 - 2} = 2$.", "$y - 3 = 2(x - 2)$."],
           "$m = 2$; $y - 3 = 2(x - 2) \\Rightarrow y = 2x - 1$. Check $(4, 7)$: $8 - 1 = 7$.")
    L.expr("**Transfer.** A pool has $500$ L after $2$ hours of filling at $150$ L per hour. Write the volume after $x$ hours. Type the right side of $y = \\ldots$",
           "150*x + 200", "500 + 150*(x - 2)",
           [("150*x + 500", "At $x = 2$ that gives $800$. Use the point $(2, 500)$."),
            ("150*x - 300", "$500 - 300 = 200$: the pool started with $200$ L.")],
           ["Point $(2, 500)$, slope $150$.", "$y - 500 = 150(x - 2)$."],
           "$y = 150x - 300 + 500 = 150x + 200$: it started with $200$ L.")
    L.num("A line passes through $(1, 2)$ and $(3, 10)$. What is its $y$-intercept?", -2, "2 - 4*1",
          [(2, "$(1, 2)$ isn't on the $y$-axis. Find the slope, then go back to $x = 0$."), (4, "That's the slope.")],
          ["Slope: $\\frac{10 - 2}{3 - 1} = 4$.", "From $(1, 2)$, step back $1$: $2 - 4$."],
          "$m = 4$; $y - 2 = 4(x - 1) \\Rightarrow y = 4x - 2$. The intercept is $-2$.")
    L.tf("True or false: $y - 3 = 2(x - 1)$ and $y = 2x + 1$ are the same line.", True,
         "Right: expanding gives $y = 2x - 2 + 3 = 2x + 1$.",
         "Expand: $y - 3 = 2x - 2$, so $y = 2x + 1$. They match.",
         ["Expand the left equation.", "$y = 2x - 2 + 3$."],
         "Point-slope and slope-intercept are two ways of writing the same line.")
    return L


def parallel_perpendicular() -> Lesson:
    L = Lesson("parallel-perpendicular", "Same slope, flipped slope",
               "Use slopes to tell whether lines are parallel or perpendicular.")
    L.mc("Two train tracks never meet. One follows $y = 2x + 1$. Which could be the other?",
         [("$y = 2x - 4$", ""), ("$y = -2x + 1$", "That slopes the other way, so they'd cross."),
          ("$y = \\frac{1}{2}x + 1$", "Different slope: they'd eventually cross."),
          ("$y = 2x + 1$", "That's the same track, not a second one.")],
         0, ["Lines that never meet have the same steepness.", "Same slope, different intercept."],
         "Parallel lines have the same slope, $2$, and different intercepts.")
    L.explain("- **Parallel** lines have **equal** slopes.\n- **Perpendicular** lines (meeting at a right angle) have slopes that are **negative reciprocals**: flip the fraction and change the sign.\n\n"
              "Slope $\\frac{2}{3}$ is perpendicular to slope $-\\frac{3}{2}$. Their product is $-1$.")
    L.num("What slope is parallel to $y = -3x + 5$?", -3, "-3",
          [(3, "Parallel means the same slope, sign included."), ("1/3", "That's perpendicular-style. Parallel keeps it the same.")],
          ["Parallel: equal slopes.", "The slope of $y = -3x + 5$ is $-3$."],
          "Parallel lines share the slope $-3$.")
    L.num("What slope is perpendicular to $y = 4x - 1$?", "-1/4", "-Rational(1,4)",
          [("1/4", "Flip **and** change the sign."), (-4, "Flip the fraction too: $4 = \\frac{4}{1}$ becomes $\\frac{1}{4}$.")],
          ["Negative reciprocal of $4$.", "Flip $\\frac{4}{1}$ to $\\frac{1}{4}$, then change the sign."],
          "The negative reciprocal of $4$ is $-\\frac{1}{4}$. Check: $4 \\times (-\\frac{1}{4}) = -1$.")
    L.num("What slope is perpendicular to slope $-\\frac{2}{5}$?", "5/2", "Rational(5,2)",
          [("-5/2", "Change the sign too: negative becomes positive."), ("2/5", "Flip the fraction as well.")],
          ["Flip: $\\frac{5}{2}$.", "Change the sign: $-$ becomes $+$."],
          "$\\frac{5}{2}$, since $-\\frac{2}{5} \\times \\frac{5}{2} = -1$.")
    L.mc("Are $y = \\frac{1}{2}x + 3$ and $y = -2x - 1$ parallel, perpendicular, or neither?",
         [("Perpendicular", ""), ("Parallel", "The slopes are different."),
          ("Neither", "Multiply the slopes: $\\frac{1}{2} \\times (-2)$."), ("The same line", "Different slopes and intercepts.")],
         0, ["Slopes: $\\frac{1}{2}$ and $-2$.", "Their product?"],
         "$\\frac{1}{2} \\times (-2) = -1$, so they're perpendicular.")
    L.expr("**Transfer.** Write the line parallel to $y = 3x - 2$ that passes through $(0, 5)$. Type the right side of $y = \\ldots$",
           "3*x + 5", "3*x + 5",
           [("-x/3 + 5", "That's perpendicular. Parallel keeps the slope $3$."),
            ("3*x - 2", "That's the original line; this one passes through $(0, 5)$.")],
           ["Same slope, $3$.", "$(0, 5)$ gives $b = 5$."],
           "$y = 3x + 5$.")
    L.tf("True or false: the lines $y = 2x + 1$ and $y = 2x + 1$ are parallel.", False,
         "They are the same line, not two parallel lines.",
         "Right: identical equations describe one line.",
         ["Are the intercepts different?", "Parallel lines never touch; these overlap everywhere."],
         "Parallel lines have the same slope but **different** intercepts. These are one line.")
    return L


LESSONS = [coordinate_plane, graph_by_points, intercepts, slope, slope_intercept_form, point_slope_form,
           parallel_perpendicular]

if __name__ == "__main__":
    for make in LESSONS:
        lesson = make().to_dict()
        write_json(PIPELINE / "drafts" / f"{lesson['skillId']}.json", lesson)
        print(f"wrote {lesson['skillId']}: {len(lesson['steps'])} steps")
