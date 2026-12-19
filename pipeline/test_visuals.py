"""Sanity checks for visuals.py. Run: python pipeline/test_visuals.py"""
from visuals import check, derive, parse, reduce_steps


def step(expr: str, value: str) -> dict:
    return {"id": "t", "type": "numericInput", "answer": {"kind": "number", "value": value, "sympy": expr}}


def main() -> None:
    steps = reduce_steps(parse("20 - (2 + 3)**2/5"))
    assert steps[0].startswith("20 - \\frac") or "\\boxed{2 + 3}" in steps[0], steps
    assert "\\boxed" in steps[0] and steps[-1] == "15", steps

    v = derive(step("3 - (-4)", "7"), "integers-add-subtract")
    assert v == {"kind": "numberLine", "params": {"start": 3, "moves": [{"op": "-", "value": -4, "delta": 4}]}}, v

    v = derive(step("-6*(-4)/3", "8"), "integers-multiply-divide")
    assert v and v["kind"] == "signs" and [t["value"] for t in v["params"]["terms"]] == [-6, -4, 3], v

    v = derive(step("Rational(2,3) + Rational(1,6)", "5/6"), "fractions-operations")
    assert v == {"kind": "fractionBars", "params": {"a": [2, 3], "b": [1, 6], "op": "+"}}, v

    s = step("45*(1 - Rational(20,100))", "36")
    s["visual"] = derive(s, "decimals-percents")
    assert s["visual"]["params"] == {"mode": "off", "pct": 20, "base": 45}, s["visual"]
    assert check(s) == []

    s["answer"]["value"] = "35"
    assert check(s), "a wrong answer must fail the visual check"

    assert derive(step("x + 1", "2"), "integers-add-subtract") is None

    # Graphs: a slope triangle between the prompt's two points, re-checked against the answer.
    g = step("(8 - 2)/(3 - 1)", "3")
    g["prompt"] = "Find the slope through $(1, 2)$ and $(3, 8)$."
    g["visual"] = derive(g, "slope")
    assert g["visual"]["kind"] == "graph" and g["visual"]["params"]["ask"]["what"] == "slope", g["visual"]
    assert g["visual"]["params"]["question"] is True
    assert check(g) == []
    g["answer"]["value"] = "2"
    assert check(g), "a wrong slope must fail the graph check"

    # Two lines: the crossing point.
    g = step("(5 - 1)/2", "2")
    g["prompt"] = "The lines $y = x + 1$ and $y = -x + 5$ cross. What is the $x$-coordinate of the crossing point?"
    g["visual"] = derive(g, "systems-by-graphing")
    p = g["visual"]["params"]
    assert p["ask"]["what"] == "x" and p["points"][-1] == {"x": "2", "y": "3", "label": "(2, 3)"}, p
    assert p["question"] is False and check(g) == []
    print("visuals: ok")


if __name__ == "__main__":
    main()
