"""Hand-written lessons for Unit 1 (Numbers and Operations). Original content.

Run: python pipeline/lessons_src/unit1.py   -> writes pipeline/drafts/*.json
Then: python pipeline/verify.py --drafts
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from authoring import Lesson  # noqa: E402
from common import PIPELINE, write_json  # noqa: E402


def integers_add_subtract() -> Lesson:
    L = Lesson("integers-add-subtract", "Walking the number line",
               "Add and subtract positive and negative integers by thinking of moves on a number line.")
    L.num("A lift starts on floor $3$. It goes down $5$ floors. Which floor is it on now? (Floors below ground are negative.)",
          -2, "3 - 5",
          [(2, "That is $5 - 3$. The lift started at $3$ and went *down* $5$, past ground level."),
           (8, "Going down means subtracting: $3 - 5$, not $3 + 5$.")],
          ["Count down from $3$ one floor at a time: $2, 1, 0, \\dots$", "After $3$ floors down you reach $0$. Two more floors down."],
          "Down $3$ floors reaches $0$, then $2$ more reaches $-2$. So $3 - 5 = -2$.",
          ok="Floor $-2$: two below ground.")
    L.explain("Think of every integer as a **position** on a number line, and adding as a **move**.\n\n"
              "Adding a positive number moves right. Adding a negative number moves left.")
    L.num("Compute $-4 + 7$.", 3, "-4 + 7",
          [(-11, "You moved left. Adding $+7$ moves **right** $7$ from $-4$."),
           (-3, "Check the sign: from $-4$, moving right $7$ passes $0$.")],
          ["Start at $-4$ and move $7$ steps to the right.", "Four steps right gets you to $0$. Three more steps?"],
          "From $-4$, four steps right reach $0$, three more reach $3$.")
    L.num("Compute $-6 + (-3)$.", -9, "-6 + (-3)",
          [(-3, "Adding a negative moves **left**, further from zero, so the size grows."),
           (9, "Both numbers are negative, so the sum is negative.")],
          ["Adding $-3$ means moving $3$ steps left.", "From $-6$, three steps left is $-9$ or $-3$?"],
          "Two moves to the left: $6$ then $3$ more. Total $-9$.")
    L.explain("Subtracting is the same as **adding the opposite**:\n\n$$a - b = a + (-b)$$\n\nSo $5 - 8 = 5 + (-8)$.")
    L.mc("Which sum means the same as $2 - (-6)$?",
         [("$2 + 6$", ""), ("$2 + (-6)$", "That keeps $-6$. Subtracting means adding the **opposite** of $-6$."),
          ("$-2 + 6$", "The first number stays $2$; only the subtracted number flips."),
          ("$2 - 6$", "Subtracting $-6$ is not the same as subtracting $6$.")],
         0, ["What is the opposite of $-6$?", "$a - b = a + (\\text{opposite of } b)$, and the opposite of $-6$ is $6$."],
         "Subtracting $-6$ means adding its opposite, $6$. So $2 - (-6) = 2 + 6 = 8$.")
    L.num("Compute $2 - (-6)$.", 8, "2 - (-6)",
          [(-4, "That is $2 - 6$. Subtracting a negative flips to adding."),
           (4, "Rewrite it first: $2 - (-6) = 2 + 6$.")],
          ["Rewrite as adding the opposite.", "$2 + 6 = ?$"],
          "$2 - (-6) = 2 + 6 = 8$.")
    L.num("Compute $-5 - 4$.", -9, "-5 - 4",
          [(-1, "That is $-5 + 4$. Subtracting $4$ moves left."),
           (1, "Subtracting a positive moves left from $-5$, further below zero.")],
          ["Rewrite: $-5 - 4 = -5 + (-4)$.", "Two moves left: $5$ and then $4$ more."],
          "$-5 - 4 = -5 + (-4) = -9$.")
    L.tf("True or false: $a - b$ and $b - a$ always give the same answer.", False,
         "Try $a = 5, b = 2$: $5 - 2 = 3$ but $2 - 5 = -3$.",
         "Right: they are opposites of each other.",
         ["Test it with small numbers, like $5$ and $2$.", "$5 - 2 = 3$. What is $2 - 5$?"],
         "$a - b$ and $b - a$ are opposites: $5 - 2 = 3$ while $2 - 5 = -3$. They match only when $a = b$.")
    L.num("**Transfer.** At dawn the temperature is $-8$ degrees. By noon it has risen $11$ degrees. What is the noon temperature?",
          3, "-8 + 11",
          [(-19, "Rising means adding: $-8 + 11$, a move to the right."),
           (-3, "From $-8$, eight degrees up reaches $0$, then $3$ more.")],
          ["Rising $11$ degrees means adding $11$.", "$-8 + 8 = 0$, and $3$ is left over."],
          "$-8 + 11 = 3$ degrees.")
    L.num("**Transfer.** A diver is at $-12$ m. A fish swims at $-4$ m. How many metres higher is the fish than the diver? (Compute $-4 - (-12)$.)",
          8, "-4 - (-12)",
          [(-16, "Subtracting $-12$ means adding $12$: $-4 + 12$."),
           (16, "The distance between $-12$ and $-4$ is less than $12$.")],
          ["Rewrite as $-4 + 12$.", "From $-4$, four steps right is $0$; eight steps are left over."],
          "$-4 - (-12) = -4 + 12 = 8$ metres.")
    return L


def integers_multiply_divide() -> Lesson:
    L = Lesson("integers-multiply-divide", "Signs that multiply",
               "Multiply and divide integers and predict the sign of the result.")
    L.num("Look at the pattern: $3 \\times 2 = 6$, $3 \\times 1 = 3$, $3 \\times 0 = 0$. Each answer drops by $3$. What should $3 \\times (-1)$ be?",
          -3, "3*(-1)",
          [(3, "Keep the pattern going: $6, 3, 0, \\dots$ the next value is $3$ less than $0$."),
           (0, "The pattern drops by $3$ every step, so it keeps going below $0$.")],
          ["Each answer is $3$ less than the one before.", "$0 - 3 = ?$"],
          "The pattern drops by $3$ each time: $6, 3, 0, -3$.")
    L.explain("A positive times a negative is **negative**. Think of $3 \\times (-2)$ as three moves of $-2$: you end at $-6$.")
    L.num("Compute $4 \\times (-5)$.", -20, "4*(-5)",
          [(20, "One factor is negative, so the product is negative."),
           (-9, "That is $4 + (-5)$ plus a slip. Multiply, don't add.")],
          ["Multiply the sizes first: $4 \\times 5$.", "One negative factor means the product is negative."],
          "$4 \\times 5 = 20$ and one factor is negative, so $-20$.")
    L.num("Now continue a new pattern: $(-3) \\times 1 = -3$, $(-3) \\times 0 = 0$. Each answer goes **up** by $3$. What is $(-3) \\times (-1)$?",
          3, "(-3)*(-1)",
          [(-3, "The answers are rising by $3$: $-3, 0, \\dots$ the next is above $0$."),
           (0, "The pattern rises by $3$ each step, so it passes $0$.")],
          ["Each answer is $3$ **more** than the one before.", "$0 + 3 = ?$"],
          "The pattern rises: $-3, 0, 3$. So a negative times a negative is positive.")
    L.explain("Sign rules for $\\times$ and $\\div$:\n\n- same signs give a **positive** result\n- different signs give a **negative** result")
    L.num("Compute $(-6) \\times (-7)$.", 42, "(-6)*(-7)",
          [(-42, "Two negatives: same signs give a positive result."),
           (-13, "That is $-6 + (-7)$. Multiply instead.")],
          ["Are the signs the same or different?", "Same signs give a positive. $6 \\times 7 = 42$."],
          "Same signs, so positive: $(-6)(-7) = 42$.")
    L.num("Compute $-36 \\div 4$.", -9, "-36/4",
          [(9, "Different signs give a negative quotient."),
           (-32, "That is $-36 + 4$. Divide instead.")],
          ["Division follows the same sign rules as multiplication.", "$36 \\div 4 = 9$, and the signs differ."],
          "Different signs, so negative: $-36 \\div 4 = -9$.")
    L.mc("What sign does $(-2) \\times (-3) \\times (-4)$ have?",
         [("Positive", "Pair them up: $(-2)(-3)$ is positive, then times $-4$."),
          ("Negative", ""),
          ("Zero", "None of the factors is $0$, so the product isn't $0$.")],
         1, ["Multiply two at a time.", "$(-2)(-3) = 6$. Then $6 \\times (-4)$?"],
         "$(-2)(-3) = 6$ and $6 \\times (-4) = -24$. An odd number of negative factors gives a negative product.")
    L.tf("True or false: $(-20) \\div (-5) = -4$.", False,
         "Same signs give a positive quotient, so it is $4$, not $-4$.",
         "Right: same signs give a positive result, $4$.",
         ["Check the signs of $-20$ and $-5$.", "Same signs, so is the result positive or negative?"],
         "$(-20) \\div (-5) = 4$ because the signs are the same.")
    L.num("**Transfer.** A phone battery loses $3$ percent every hour. What is the total change after $5$ hours? (Compute $5 \\times (-3)$.)",
          -15, "5*(-3)",
          [(15, "The battery is losing charge, so the change is negative."),
           (2, "That is $5 + (-3)$. Five hours of $-3$ each is a product.")],
          ["Each hour adds a change of $-3$.", "$5 \\times 3 = 15$, with one negative factor."],
          "$5 \\times (-3) = -15$, a drop of $15$ percent.")
    L.num("**Transfer.** A stock fell a total of $-24$ points over $6$ equal days. What was the change each day?",
          -4, "-24/6",
          [(4, "Each day it fell, so the daily change is negative."),
           (-18, "That is $-24 + 6$. Split the total into $6$ equal parts.")],
          ["Divide the total change by the number of days.", "$24 \\div 6 = 4$, and the signs differ."],
          "$-24 \\div 6 = -4$ points per day.")
    return L


def order_of_operations() -> Lesson:
    L = Lesson("order-of-operations", "Who goes first?",
               "Evaluate expressions using the order of operations: grouping, exponents, multiply/divide, add/subtract.")
    L.mc("Two friends work out $2 + 3 \\times 4$. One gets $20$, the other $14$. Who is right?",
         [("$20$", "That does $2 + 3$ first. Multiplication goes before addition."),
          ("$14$", ""),
          ("Both are fine", "Math needs one agreed answer, or nobody could read each other's work.")],
         1, ["Which happens first: $+$ or $\\times$?", "Do $3 \\times 4 = 12$ first, then add $2$."],
         "Multiplication comes before addition: $3 \\times 4 = 12$, then $2 + 12 = 14$.",
         sympy="2 + 3*4")
    L.explain("The agreed order:\n\n1. Grouping: $( \\ )$\n2. Exponents\n3. $\\times$ and $\\div$, left to right\n4. $+$ and $-$, left to right")
    L.num("Compute $10 - 2 \\times 3$.", 4, "10 - 2*3",
          [(24, "That subtracts first: $(10 - 2) \\times 3$. Multiply first."),
           (-4, "Check: $10 - 6$ is positive.")],
          ["Find the multiplication and do it first.", "$2 \\times 3 = 6$, then $10 - 6$."],
          "$2 \\times 3 = 6$, then $10 - 6 = 4$.")
    L.num("Compute $(10 - 2) \\times 3$.", 24, "(10 - 2)*3",
          [(4, "The parentheses change the order: do $10 - 2$ first here."),
           (16, "Multiply the whole group by $3$, not just the $2$.")],
          ["Grouping comes first.", "$10 - 2 = 8$, then $8 \\times 3$."],
          "Parentheses first: $8 \\times 3 = 24$.")
    L.num("Compute $3 + 2^3$.", 11, "3 + 2**3",
          [(125, "That adds first: $5^3$. Exponents come before addition."),
           (9, "$2^3$ means $2 \\times 2 \\times 2$, not $2 \\times 3$.")],
          ["Do the exponent first.", "$2^3 = 8$, then add $3$."],
          "$2^3 = 8$ and $3 + 8 = 11$.")
    L.explain("Multiplication and division are **partners**: do whichever comes first, reading left to right. Same for addition and subtraction.")
    L.num("Compute $24 \\div 4 \\times 2$.", 12, "24/4*2",
          [(3, "That does $4 \\times 2$ first. Partners go left to right, so divide first."),
           (48, "Check the order: $24 \\div 4$ comes first.")],
          ["$\\div$ and $\\times$ are partners. Which is further left?", "$24 \\div 4 = 6$, then $6 \\times 2$."],
          "Left to right: $24 \\div 4 = 6$, then $6 \\times 2 = 12$.")
    L.num("Compute $8 - 3 + 2$.", 7, "8 - 3 + 2",
          [(3, "That does $3 + 2$ first. Go left to right: subtract first."),
           (13, "Only the $3$ is subtracted.")],
          ["Go left to right.", "$8 - 3 = 5$, then $5 + 2$."],
          "Left to right: $8 - 3 = 5$, then $5 + 2 = 7$.")
    L.num("Compute $2 \\times (1 + 3)^2$.", 32, "2*(1 + 3)**2",
          [(64, "Square only the group: $4^2 = 16$, then times $2$."),
           (20, "Do the grouping first: $1 + 3 = 4$, then square it.")],
          ["Inside the parentheses first.", "$4^2 = 16$, then $2 \\times 16$."],
          "$(1 + 3) = 4$, $4^2 = 16$, $2 \\times 16 = 32$.")
    L.order("Put the moves in order to evaluate $20 - (2 + 3)^2 \\div 5$.",
            ["$2 + 3 = 5$", "$5^2 = 25$", "$25 \\div 5 = 5$", "$20 - 5 = 15$"],
            [2, 0, 3, 1],
            ["Grouping first, then exponents.", "After squaring, divide before you subtract."],
            "Grouping $(2 + 3) = 5$, exponent $5^2 = 25$, divide $25 \\div 5 = 5$, subtract $20 - 5 = 15$.")
    L.num("**Transfer.** You buy $3$ notebooks at $4$ dollars each and one pen for $2$ dollars. Total cost: $3 \\times 4 + 2$. How many dollars?",
          14, "3*4 + 2",
          [(18, "That is $3 \\times (4 + 2)$, which would mean each notebook came with a pen."),
           (9, "Multiply first: $3 \\times 4 = 12$.")],
          ["Multiply before adding.", "$3 \\times 4 = 12$. Add the pen."],
          "$3 \\times 4 = 12$ for notebooks, plus $2$ for the pen: $14$ dollars.")
    L.num("**Transfer.** Four friends split a bill of $30$ dollars plus a $6$ dollar tip equally. Each pays $(30 + 6) \\div 4$. How many dollars?",
          9, "(30 + 6)/4",
          [(31.5, "Without the parentheses only the tip would be split. Add first."),
           (36, "That is the total. Now share it between $4$ friends.")],
          ["The parentheses say: add first.", "$36 \\div 4 = ?$"],
          "$30 + 6 = 36$, and $36 \\div 4 = 9$ dollars each.")
    return L


def fractions_operations() -> Lesson:
    L = Lesson("fractions-operations", "Pieces of a whole",
               "Add, subtract, multiply and divide fractions.")
    L.mc("You eat $\\frac{1}{2}$ of a pizza, then $\\frac{1}{4}$ of the same pizza. How much did you eat?",
         [("$\\frac{2}{6}$", "Adding tops and bottoms gives $\\frac{2}{6} = \\frac{1}{3}$, less than the $\\frac{1}{2}$ you started with!"),
          ("$\\frac{3}{4}$", ""),
          ("$\\frac{1}{8}$", "That is $\\frac{1}{2} \\times \\frac{1}{4}$. You ate both pieces, so add.")],
         1, ["Cut the half into quarters.", "$\\frac{1}{2} = \\frac{2}{4}$. Add $\\frac{1}{4}$."],
         "$\\frac{1}{2} = \\frac{2}{4}$, and $\\frac{2}{4} + \\frac{1}{4} = \\frac{3}{4}$.",
         sympy="Rational(1,2) + Rational(1,4)")
    L.explain("To add or subtract fractions, first make the **bottoms (denominators) match**. Then add or subtract the tops.\n\n$$\\frac{1}{3} + \\frac{1}{6} = \\frac{2}{6} + \\frac{1}{6} = \\frac{3}{6}$$")
    L.num("Compute $\\frac{2}{3} + \\frac{1}{6}$. (Type a fraction like 5/6.)", "5/6", "Rational(2,3) + Rational(1,6)",
          [("3/9", "Tops and bottoms can't be added straight across. Rewrite $\\frac{2}{3}$ in sixths."),
           ("3/6", "$\\frac{2}{3}$ is $\\frac{4}{6}$, not $\\frac{2}{6}$.")],
          ["Rewrite $\\frac{2}{3}$ with denominator $6$.", "$\\frac{2}{3} = \\frac{4}{6}$. Now add $\\frac{1}{6}$."],
          "$\\frac{2}{3} = \\frac{4}{6}$, and $\\frac{4}{6} + \\frac{1}{6} = \\frac{5}{6}$.")
    L.num("Compute $\\frac{3}{4} - \\frac{1}{3}$.", "5/12", "Rational(3,4) - Rational(1,3)",
          [("2/1", "Subtract tops only after the bottoms match."),
           ("1/12", "$\\frac{3}{4} = \\frac{9}{12}$ and $\\frac{1}{3} = \\frac{4}{12}$.")],
          ["A common denominator of $4$ and $3$ is $12$.", "$\\frac{9}{12} - \\frac{4}{12} = ?$"],
          "$\\frac{9}{12} - \\frac{4}{12} = \\frac{5}{12}$.")
    L.explain("Multiplying is easier: **tops times tops, bottoms times bottoms**.\n\n$$\\frac{2}{3} \\times \\frac{4}{5} = \\frac{8}{15}$$\n\n\"Half of a third\" is $\\frac{1}{2} \\times \\frac{1}{3} = \\frac{1}{6}$.")
    L.num("Compute $\\frac{3}{5} \\times \\frac{2}{7}$.", "6/35", "Rational(3,5)*Rational(2,7)",
          [("5/12", "That adds tops and bottoms. For multiplying, multiply them."),
           ("21/10", "That is dividing (flip and multiply). Here just multiply straight across.")],
          ["Multiply the tops, then the bottoms.", "$3 \\times 2 = 6$ and $5 \\times 7 = 35$."],
          "$\\frac{3 \\times 2}{5 \\times 7} = \\frac{6}{35}$.")
    L.mc("How many $\\frac{1}{4}$-cup scoops fit in $3$ cups?",
         [("$\\frac{3}{4}$", "That is $3 \\times \\frac{1}{4}$, one scoop for each cup. Each cup holds several scoops."),
          ("$12$", ""),
          ("$7$", "Each cup holds $4$ scoops, so it's $3$ groups of $4$.")],
         1, ["How many quarter-cups are in one cup?", "Four per cup, three cups."],
         "$3 \\div \\frac{1}{4} = 3 \\times 4 = 12$ scoops.",
         sympy="3 / Rational(1,4)")
    L.explain("Dividing by a fraction is multiplying by its **flip** (reciprocal):\n\n$$\\frac{a}{b} \\div \\frac{c}{d} = \\frac{a}{b} \\times \\frac{d}{c}$$")
    L.num("Compute $\\frac{2}{3} \\div \\frac{4}{9}$.", "3/2", "Rational(2,3) / Rational(4,9)",
          [("8/27", "That multiplies without flipping. Flip the second fraction first."),
           ("2/3", "Flip the **second** fraction, not the first.")],
          ["Rewrite as $\\frac{2}{3} \\times \\frac{9}{4}$.", "$\\frac{18}{12}$ simplifies to?"],
          "$\\frac{2}{3} \\times \\frac{9}{4} = \\frac{18}{12} = \\frac{3}{2}$.")
    L.tf("True or false: $\\frac{1}{2} + \\frac{1}{3} = \\frac{2}{5}$.", False,
         "$\\frac{2}{5}$ is less than $\\frac{1}{2}$, but you added something more. The real sum is $\\frac{5}{6}$.",
         "Right. The sum is $\\frac{3}{6} + \\frac{2}{6} = \\frac{5}{6}$.",
         ["Is $\\frac{2}{5}$ bigger or smaller than $\\frac{1}{2}$?", "Use sixths: $\\frac{3}{6} + \\frac{2}{6}$."],
         "$\\frac{1}{2} + \\frac{1}{3} = \\frac{3}{6} + \\frac{2}{6} = \\frac{5}{6}$, not $\\frac{2}{5}$.")
    L.num("**Transfer.** A recipe needs $\\frac{3}{4}$ cup of flour. You make half the recipe. How many cups of flour?",
          "3/8", "Rational(3,4)*Rational(1,2)",
          [("1/4", "That subtracts $\\frac{1}{2}$. Half **of** something means multiply."),
           ("3/2", "That doubles it. Half the recipe means $\\times \\frac{1}{2}$.")],
          ["\"Half of\" means multiply by $\\frac{1}{2}$.", "$\\frac{3}{4} \\times \\frac{1}{2} = \\frac{3}{?}$"],
          "$\\frac{3}{4} \\times \\frac{1}{2} = \\frac{3}{8}$ cup.")
    L.num("**Transfer.** A ribbon is $\\frac{5}{2}$ metres long. How many $\\frac{1}{2}$-metre pieces can you cut?",
          5, "Rational(5,2) / Rational(1,2)",
          [("5/4", "That multiplies by $\\frac{1}{2}$. Counting pieces means dividing."),
           (2, "Each metre gives two half-metre pieces, and there are $2.5$ metres.")],
          ["How many halves are in $\\frac{5}{2}$?", "$\\frac{5}{2} \\div \\frac{1}{2} = \\frac{5}{2} \\times 2$."],
          "$\\frac{5}{2} \\times 2 = 5$ pieces.")
    return L


def decimals_percents() -> Lesson:
    L = Lesson("decimals-percents", "Out of a hundred",
               "Convert between fractions, decimals and percents, and find a percent of a number.")
    L.mc("Which is the better test score: $\\frac{18}{25}$ or $\\frac{14}{20}$?",
         [("$\\frac{18}{25}$", ""),
          ("$\\frac{14}{20}$", "Compare them out of $100$: $\\frac{14}{20} = \\frac{70}{100}$ and $\\frac{18}{25} = \\frac{72}{100}$."),
          ("They are equal", "Rewrite both out of $100$ and compare.")],
         0, ["Rewrite each as a number out of $100$.", "$\\frac{18}{25} = \\frac{72}{100}$. What about $\\frac{14}{20}$?"],
         "$\\frac{18}{25} = 72\\%$ and $\\frac{14}{20} = 70\\%$, so $\\frac{18}{25}$ is better.")
    L.explain("**Percent** means \"out of $100$\". So $37\\%$ is $\\frac{37}{100} = 0.37$.\n\nTo turn a decimal into a percent, move the decimal point two places right: $0.6 = 60\\%$.")
    L.num("Write $45\\%$ as a decimal.", 0.45, "Rational(45,100)",
          [(4.5, "Percent means divide by $100$: move the point **two** places left."),
           (45, "That is still the percent number. Divide by $100$.")],
          ["$45\\% = \\frac{45}{100}$.", "Move the decimal point two places left in $45$."],
          "$45\\% = \\frac{45}{100} = 0.45$.")
    L.num("Write $\\frac{3}{8}$ as a percent. (Type just the number, like 12.5)", 37.5, "Rational(3,8)*100",
          [(0.375, "That is the decimal. Multiply by $100$ for a percent."),
           (38, "Keep the exact value: $\\frac{3}{8} = 0.375$.")],
          ["First divide: $3 \\div 8$.", "$0.375 \\times 100 = ?$"],
          "$\\frac{3}{8} = 0.375 = 37.5\\%$.")
    L.explain("To find a percent **of** a number, multiply by the decimal:\n\n$$20\\% \\text{ of } 50 = 0.2 \\times 50 = 10$$")
    L.num("What is $15\\%$ of $80$?", 12, "Rational(15,100)*80",
          [(120, "Use the decimal $0.15$, not $1.5$."),
           (65, "That subtracts $15$. \"Of\" means multiply.")],
          ["$15\\% = 0.15$.", "$0.15 \\times 80$: $10\\%$ is $8$, $5\\%$ is $4$."],
          "$0.15 \\times 80 = 12$.")
    L.num("Compute $0.4 \\times 0.3$.", 0.12, "Rational(4,10)*Rational(3,10)",
          [(1.2, "Count decimal places: $0.4$ and $0.3$ have one each, so the answer has two."),
           (0.7, "That is $0.4 + 0.3$. Multiply instead.")],
          ["Multiply $4 \\times 3$, then place the point.", "Two decimal places in total: $0.12$ or $1.2$?"],
          "$4 \\times 3 = 12$; two decimal places gives $0.12$.")
    L.tf("True or false: $0.5$ is greater than $0.45$.", True,
         "Right: $0.50 > 0.45$.",
         "Line up the places: $0.50$ versus $0.45$. Fifty hundredths beats forty-five.",
         ["Write both with two decimal places.", "$0.50$ vs $0.45$."],
         "$0.5 = 0.50$, and $50$ hundredths is more than $45$ hundredths.")
    L.mc("A shirt costs $40$ dollars and is $25\\%$ off. What is the sale price?",
         [("$10$ dollars", "That is the discount. Subtract it from the price."),
          ("$30$ dollars", ""),
          ("$15$ dollars", "$25\\%$ of $40$ is $10$, not $25$.")],
         1, ["Find $25\\%$ of $40$ first.", "The discount is $10$ dollars. What's left?"],
         "Discount $= 0.25 \\times 40 = 10$, so the price is $40 - 10 = 30$ dollars.",
         sympy="40 - Rational(25,100)*40")
    L.num("**Transfer.** A phone battery is at $64\\%$ and holds $4000$ units when full. How many units are left?",
          2560, "Rational(64,100)*4000",
          [(256, "Check the decimal: $64\\% = 0.64$."),
           (1440, "That is the used part. The battery has $64\\%$ left.")],
          ["Find $64\\%$ of $4000$.", "$0.64 \\times 4000$: $1\\%$ is $40$."],
          "$0.64 \\times 4000 = 2560$ units.")
    L.num("**Transfer.** A town of $2500$ people grows by $8\\%$. What is the new population?",
          2700, "2500*(1 + Rational(8,100))",
          [(200, "That is the growth. Add it to the old population."),
           (2508, "$8\\%$ is not $8$ people. Find $8\\%$ of $2500$.")],
          ["Growth $= 8\\%$ of $2500$.", "$0.08 \\times 2500 = 200$. New total?"],
          "Growth $= 200$, so $2500 + 200 = 2700$.")
    return L


LESSONS = [integers_add_subtract, integers_multiply_divide, order_of_operations, fractions_operations, decimals_percents]

if __name__ == "__main__":
    for make in LESSONS:
        lesson = make().to_dict()
        write_json(PIPELINE / "drafts" / f"{lesson['skillId']}.json", lesson)
        print(f"wrote {lesson['skillId']}: {len(lesson['steps'])} steps")
