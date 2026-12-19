"""Sanity checks for visuals.py. Run: python pipeline/test_visuals.py"""
from visuals import check, derive, parse, reduce_steps


def step(expr: str, value: str) -> dict:
    return {"id": "t", "type": "numericInput", "answer": {"value": value, "sympy": expr}}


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
    print("visuals: ok")


if __name__ == "__main__":
    main()
