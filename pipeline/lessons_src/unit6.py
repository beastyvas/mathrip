"""Hand-written lessons for Unit 6 (Systems of Equations). Original content.

Run: python pipeline/lessons_src/unit6.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts

A system's answer is asked one variable at a time. Each step's equation is the system with the other
variable already substituted, so verify.py re-solves it with SymPy.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402


def eq(lhs: str, rhs: str) -> str:
    return f"({lhs}) - ({rhs})"


def systems_by_graphing() -> Lesson:
    L = Lesson("systems-by-graphing", "Where two lines meet",
               "Understand a system's solution as the point where two lines cross.")
    L.mc("Plan A costs $y = 2x + 10$ dollars and plan B costs $y = 4x$ for $x$ months. Which point is on **both** lines?",
         [("$(5, 20)$", ""), ("$(5, 10)$", "Plan B at $x = 5$ is $20$, not $10$."),
          ("$(2, 14)$", "Plan B at $x = 2$ is $8$."), ("$(10, 30)$", "Plan B at $x = 10$ is $40$.")],
         0, ["Test each point in both equations.", "$x = 5$: $2(5) + 10 = 20$ and $4(5) = 20$."],
         "At $x = 5$ both plans cost $20$ dollars, so $(5, 20)$ is on both lines.")
    L.explain("A **system** is two equations at once. Its solution is a point that makes **both** true: where the two lines cross.\n\n"
              "- Lines cross once: one solution.\n- Parallel lines: no solution.\n- Same line: infinitely many solutions.")
    L.tf("True or false: $(1, 3)$ solves the system $y = x + 2$ and $y = 3x$.", True,
         "Right: $1 + 2 = 3$ and $3(1) = 3$.", "Check both: $1 + 2 = 3$ and $3 \\times 1 = 3$. Both hold.",
         ["Substitute into the first equation.", "Then the second."],
         "Both equations give $y = 3$ at $x = 1$, so $(1, 3)$ is the crossing point.")
    L.tf("True or false: $(2, 5)$ solves the system $y = 2x + 1$ and $y = x + 4$.", False,
         "Check the second: $2 + 4 = 6$, not $5$.", "Right: it's on the first line but not the second.",
         ["Check both equations.", "$2 + 4 = ?$"],
         "$(2, 5)$ is on $y = 2x + 1$, but $y = x + 4$ gives $6$. A solution must satisfy both.")
    L.plot_points("The lines $y = x + 2$ and $y = -2x + 5$ are drawn. Tap the point that solves the system.", [(1, 3)],
                  "solve([y - (x + 2), y - (-2*x + 5)], [x, y])", {"x": [-4, 5], "y": [-3, 7]},
                  ["Find where the two lines cross.", "Check your point in both: $x + 2$ and $-2x + 5$ must give the same $y$."],
                  "They cross at $(1, 3)$: $1 + 2 = 3$ and $-2(1) + 5 = 3$.",
                  lines=[{"sympy": "x + 2", "tex": "y = x + 2"}, {"sympy": "-2*x + 5", "tex": "y = -2x + 5"}])
    L.mc("How many solutions does $y = 3x + 1$, $y = 3x - 2$ have?",
         [("None", ""), ("One", "Same slope, different intercepts: the lines never cross."),
          ("Two", "Two straight lines cross at most once."), ("Infinitely many", "That needs the same line.")],
         0, ["Compare the slopes.", "Same slope means parallel."],
         "Both have slope $3$ with different intercepts: parallel, so no solution.")
    L.num("The lines $y = x + 1$ and $y = -x + 5$ cross. What is the $x$-coordinate of the crossing point?", 2, "(5 - 1)/2",
          [(3, "That's the $y$-coordinate."), (4, "Set them equal: $x + 1 = -x + 5$, so $2x = 4$.")],
          ["Where they cross, the $y$-values are equal.", "$x + 1 = -x + 5$."],
          "$x + 1 = -x + 5 \\Rightarrow 2x = 4 \\Rightarrow x = 2$.", equation=eq("x + 1", "-x + 5"))
    L.num("For the same lines, what is the $y$-coordinate of the crossing point?", 3, "2 + 1",
          [(2, "That's $x$. Put $x = 2$ into $y = x + 1$."), (7, "$y = -2 + 5$ or $y = 2 + 1$.")],
          ["Use $x = 2$ in either equation.", "$y = 2 + 1$."],
          "$y = 3$, so the lines meet at $(2, 3)$.")
    L.num("**Transfer.** Using plans A ($y = 2x + 10$) and B ($y = 4x$), after how many months do they cost the same?",
          5, "10/2", [(10, "Set $2x + 10 = 4x$; then $10 = 2x$."), (20, "That's the cost, not the months.")],
          ["$2x + 10 = 4x$.", "$10 = 2x$."],
          "$x = 5$ months, when both cost $20$. After that, plan A is cheaper.", equation=eq("2*x + 10", "4*x"))
    return L


def systems_by_substitution() -> Lesson:
    L = Lesson("systems-by-substitution", "Swap it in",
               "Solve a system by replacing one variable with an expression from the other equation.")
    L.num("If $y = 2x$ and $x + y = 12$, what is $x$?", 4, "12/3",
          [(6, "Replace $y$ with $2x$: $x + 2x = 12$."), (12, "Combine: $3x = 12$.")],
          ["Swap $y$ for $2x$ in the second equation.", "$3x = 12$."],
          "$x + 2x = 12 \\Rightarrow 3x = 12 \\Rightarrow x = 4$ (and $y = 8$).", equation=eq("x + 2*x", "12"))
    L.explain("**Substitution**: when one equation says what a variable equals, **swap** that expression into the other equation.\n\n"
              "$y = x + 3$ and $2x + y = 18$: swap $y$ to get $2x + (x + 3) = 18$, so $3x = 15$, $x = 5$, and $y = 8$.")
    L.order("Put the steps for solving $y = x + 3$, $2x + y = 18$ in order.",
            ["$2x + (x + 3) = 18$", "$3x + 3 = 18$", "$x = 5$", "$y = 5 + 3 = 8$"], [3, 1, 0, 2],
            ["Substitute first.", "Solve for $x$, then find $y$."],
            "Substitute, combine, solve for $x$, then use $y = x + 3$.")
    L.num("Solve $y = 3x - 1$ and $x + y = 7$. What is $x$?", 2, "(7 + 1)/4",
          [("3/2", "Careful: $x + 3x - 1 = 7$ gives $4x = 8$."),
           (5, "That's $y$.")],
          ["$x + (3x - 1) = 7$.", "$4x - 1 = 7$."],
          "$4x - 1 = 7 \\Rightarrow 4x = 8 \\Rightarrow x = 2$.", equation=eq("x + 3*x - 1", "7"))
    L.num("For that system ($y = 3x - 1$), what is $y$?", 5, "3*2 - 1",
          [(6, "$3 \\times 2 - 1$, don't forget the $-1$."), (2, "That's $x$.")],
          ["Use $x = 2$.", "$3(2) - 1$."],
          "$y = 5$. Check in $x + y = 7$: $2 + 5 = 7$.")
    L.num("Solve $x = 2y$ and $3x - y = 15$. What is $y$?", 3, "15/5",
          [(6, "That's $x$."), (5, "$3(2y) - y = 6y - y = 5y$.")],
          ["Swap $x$ for $2y$: $3(2y) - y = 15$.", "$5y = 15$."],
          "$6y - y = 15 \\Rightarrow 5y = 15 \\Rightarrow y = 3$, and $x = 6$.", equation=eq("3*2*x - x", "15"))
    L.num("**Transfer.** Tickets: an adult costs twice a child's ticket, $a = 2c$. One adult and one child cost $27$ dollars. What does a child's ticket cost?",
          9, "27/3", [(18, "That's the adult ticket."), ("27/2", "Substitute: $2c + c = 27$.")],
          ["$a + c = 27$ with $a = 2c$.", "$3c = 27$."],
          "$2c + c = 27 \\Rightarrow c = 9$ dollars, and the adult ticket is $18$.", equation=eq("2*x + x", "27"))
    L.num("**Transfer.** Two numbers add to $20$, and one is $4$ more than the other. What is the smaller number?",
          8, "(20 - 4)/2", [(12, "That's the larger one."), (10, "That would make them equal.")],
          ["Let them be $x$ and $x + 4$.", "$x + (x + 4) = 20$."],
          "$2x + 4 = 20 \\Rightarrow x = 8$, so the numbers are $8$ and $12$.", equation=eq("x + x + 4", "20"))
    return L


def systems_by_elimination() -> Lesson:
    L = Lesson("systems-by-elimination", "Add to cancel",
               "Solve a system by adding or subtracting equations so one variable cancels.")
    L.num("Add these equations: $x + y = 10$ and $x - y = 4$. You get $2x = 14$. What is $x$?", 7, "14/2",
          [(14, "That's $2x$. Divide by $2$."), (3, "Divide $14$ by $2$.")],
          ["The $y$'s cancel: $+y$ and $-y$.", "$2x = 14$."],
          "$x = 7$, and then $7 + y = 10$ gives $y = 3$.", equation=eq("2*x", "14"))
    L.explain("**Elimination**: line the equations up and **add or subtract** them so one variable disappears.\n\n"
              "If no variable cancels yet, multiply one equation first so the coefficients are opposites.\n\n"
              "$\\begin{aligned} 2x + y &= 7 \\\\ x - y &= 2 \\end{aligned}$ → add: $3x = 9$, so $x = 3$, $y = 1$.")
    L.num("Solve $2x + y = 7$ and $x - y = 2$. What is $y$?", 1, "7 - 2*3",
          [(3, "That's $x$. Put $x = 3$ into $x - y = 2$."), (-1, "$3 - y = 2$ gives $y = 1$.")],
          ["Add the equations: $3x = 9$, so $x = 3$.", "$3 - y = 2$."],
          "$x = 3$; then $3 - y = 2$, so $y = 1$.", equation=eq("3 - x", "2"))
    L.mc("For $3x + 2y = 16$ and $x + 2y = 8$, which move eliminates $y$ fastest?",
         [("Subtract the second equation from the first", ""),
          ("Add the equations", "That gives $4y$: the $y$'s pile up instead of cancelling."),
          ("Multiply the first by $2$", "The $y$ coefficients are already equal; just subtract."),
          ("Divide the second by $2$", "That doesn't make anything cancel.")],
         0, ["Both have $+2y$.", "Equal terms cancel when you subtract."],
         "Subtracting gives $2x = 8$, so $x = 4$, then $4 + 2y = 8$ gives $y = 2$.")
    L.num("Solve $3x + 2y = 16$ and $x + 2y = 8$. What is $x$?", 4, "(16 - 8)/2",
          [(8, "That's $2x$."), (6, "Subtract: $3x - x = 2x$ and $16 - 8 = 8$.")],
          ["Subtract: $2x = 8$.", "$x = 4$."],
          "$2x = 8 \\Rightarrow x = 4$, and $y = 2$.", equation=eq("2*x", "16 - 8"))
    L.num("Solve $x + 3y = 11$ and $2x - y = 1$. Multiply the second by $3$ first. What is $x$?", 2, "14/7",
          [(3, "That's $y$."), (14, "That's $7x$; divide by $7$.")],
          ["$6x - 3y = 3$. Add to the first: $7x = 14$.", "$x = 2$."],
          "$7x = 14 \\Rightarrow x = 2$, then $2 + 3y = 11$ gives $y = 3$.", equation=eq("7*x", "14"))
    L.num("**Transfer.** $2$ coffees and $1$ muffin cost $9$ dollars; $1$ coffee and $1$ muffin cost $6$ dollars. What does a coffee cost?",
          3, "9 - 6", [(6, "That's one coffee **and** a muffin."), (15, "Subtract the equations, don't add.")],
          ["Subtract: $(2c + m) - (c + m) = 9 - 6$.", "The muffins cancel."],
          "$c = 3$ dollars, so a muffin is $6 - 3 = 3$ dollars.", equation=eq("2*x - x", "9 - 6"))
    L.tf("True or false: for elimination, you can multiply an equation by any non-zero number without changing its solutions.", True,
         "Right: both sides scale together, so the balance holds.",
         "Doubling both sides of $x + y = 5$ gives $2x + 2y = 10$, which has exactly the same solutions.",
         ["Think of the balance: double both sides.", "Does that change which $(x, y)$ work?"],
         "Multiplying both sides by the same non-zero number keeps the equation true for exactly the same points.")
    return L


def systems_applications() -> Lesson:
    L = Lesson("systems-applications", "Two unknowns, two facts",
               "Set up and solve systems of equations for real situations.")
    L.num("A farm has chickens and cows: $10$ animals and $28$ legs. How many cows? (Chickens have $2$ legs, cows $4$.)",
          4, "(28 - 2*10)/2",
          [(6, "That's the chickens."), (7, "If all $10$ were chickens: $20$ legs. Each cow adds $2$ more.")],
          ["$c + w = 10$ and $2c + 4w = 28$.", "Substitute $c = 10 - w$."],
          "$2(10 - w) + 4w = 28 \\Rightarrow 2w = 8 \\Rightarrow w = 4$ cows, $6$ chickens.", equation=eq("2*(10 - x) + 4*x", "28"))
    L.explain("Recipe for word problems with two unknowns:\n\n1. Name the two unknowns.\n2. Write **one equation per fact** (usually a count and a total).\n3. Solve by substitution or elimination.\n4. Check the answer in the story.")
    L.mc("A shop sells pens for $2$ dollars and notebooks for $5$ dollars. You buy $8$ items for $28$ dollars. Which system fits?",
         [("$p + n = 8$ and $2p + 5n = 28$", ""), ("$p + n = 28$ and $2p + 5n = 8$", "The count is $8$ and the money is $28$."),
          ("$2p + n = 8$ and $p + 5n = 28$", "Prices belong in the money equation only."),
          ("$p + n = 8$ and $5p + 2n = 28$", "Pens cost $2$, notebooks $5$.")],
         0, ["One equation counts items.", "The other adds up money."],
         "Count: $p + n = 8$. Money: $2p + 5n = 28$.")
    L.num("Solve it: how many notebooks did you buy?", 4, "(28 - 2*8)/3",
          [(6, "With $6$ notebooks and $2$ pens: $4 + 30 = 34$ dollars, not $28$."), (12, "That's the extra money; each notebook costs $3$ more than a pen.")],
          ["$p = 8 - n$.", "$2(8 - n) + 5n = 28 \\Rightarrow 3n = 12$."],
          "$16 + 3n = 28 \\Rightarrow n = 4$ notebooks and $4$ pens.", equation=eq("2*(8 - x) + 5*x", "28"))
    L.num("Two numbers have a sum of $30$ and a difference of $8$. What is the larger number?", 19, "(30 + 8)/2",
          [(11, "That's the smaller one."), (38, "Divide by $2$ after adding.")],
          ["$x + y = 30$, $x - y = 8$.", "Add: $2x = 38$."],
          "$2x = 38 \\Rightarrow x = 19$, $y = 11$.", equation=eq("2*x", "38"))
    L.num("**Transfer.** A concert sold $200$ tickets. Adults paid $15$ dollars, students $10$ dollars, total $2500$ dollars. How many student tickets?",
          100, "(15*200 - 2500)/5",
          [(300, "Too many: the total is only $200$ tickets."),
           (50, "Set up $a + s = 200$, $15a + 10s = 2500$.")],
          ["$a = 200 - s$.", "$15(200 - s) + 10s = 2500 \\Rightarrow 5s = 500$."],
          "$3000 - 5s = 2500 \\Rightarrow s = 100$ students and $100$ adults.", equation=eq("15*(200 - x) + 10*x", "2500"))
    L.num("**Transfer.** A boat goes $24$ km downstream in $2$ hours and back upstream in $3$ hours. Speeds: $b + c = 12$, $b - c = 8$. What is the current $c$ in km/h?",
          2, "(12 - 8)/2", [(10, "That's the boat's speed."), (4, "Subtract the equations: $2c = 4$.")],
          ["Subtract: $2c = 12 - 8$.", "$c = 2$."],
          "$2c = 4 \\Rightarrow c = 2$ km/h; the boat does $10$ km/h in still water.", equation=eq("2*x", "4"))
    L.tf("True or false: you should always check a system's answer in the original story.", True,
         "Right: it catches setup mistakes the algebra can't.",
         "A check catches mixed-up equations. $4$ cows and $6$ chickens: $10$ animals, $16 + 12 = 28$ legs. ✓",
         ["Does your answer fit every fact?", "Count and total."],
         "Plug back into the story: it catches mistakes in setting up, not just in solving.")
    return L


LESSONS = [systems_by_graphing, systems_by_substitution, systems_by_elimination, systems_applications]

if __name__ == "__main__":
    for make in LESSONS:
        lesson = make().to_dict()
        write_json(PIPELINE / "drafts" / f"{lesson['skillId']}.json", lesson)
        print(f"wrote {lesson['skillId']}: {len(lesson['steps'])} steps")
