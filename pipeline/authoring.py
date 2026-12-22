"""Helpers for hand-authoring lessons in Python (used when writing lessons without the API).

Each helper returns one step dict matching schema/lesson.schema.json.
"""
from __future__ import annotations

import json

ORIGINAL = {"title": "Original lesson (Axiom)", "url": "", "license": "Original", "adapted": False}


def _params(plot=None, **kw) -> dict | None:
    """Extra information for a plain question. plot: the curve picture it wants (see curves.py)."""
    params = {k: v for k, v in kw.items() if v}
    kind = "form" if "form" in params else "equation" if params else "plot"
    if plot:
        params["plot"] = plot
    return {"kind": kind, "params": json.dumps(params)} if params else None


class Lesson:
    def __init__(self, skill_id: str, title: str, objective: str, source: dict | None = None):
        self.skill_id, self.title, self.objective = skill_id, title, objective
        self.source = source or ORIGINAL
        self.steps: list[dict] = []

    def _id(self) -> str:
        return f"{self.skill_id}-s{len(self.steps) + 1:02d}"

    def _add(self, **kw) -> "Lesson":
        base = {"id": self._id(), "choices": None, "commonWrongAnswers": None,
                "feedback": {"correct": "", "incorrect": ""}, "hints": [], "explanation": "", "widget": None,
                "answer": {"kind": "none", "value": "", "tolerance": None, "sympy": None}}
        base.update(kw)
        self.steps.append(base)
        return self

    def explain(self, prompt: str) -> "Lesson":
        return self._add(type="explainer", prompt=prompt)

    def mc(self, prompt, choices, correct, hints, explanation, ok="Yes!", no="Not quite.", sympy=None, plot=None):
        """choices: list of (text, feedback)."""
        return self._add(
            type="multipleChoice", prompt=prompt,
            choices=[{"text": t, "isCorrect": i == correct, "feedback": f} for i, (t, f) in enumerate(choices)],
            answer={"kind": "choiceIndex", "value": str(correct), "tolerance": None, "sympy": sympy},
            feedback={"correct": ok, "incorrect": no}, hints=hints, explanation=explanation, widget=_params(plot=plot))

    def tf(self, prompt, is_true, true_fb, false_fb, hints, explanation, ok="Right.", no="Not quite."):
        return self._add(
            type="trueFalse", prompt=prompt,
            choices=[{"text": "True", "isCorrect": is_true, "feedback": true_fb},
                     {"text": "False", "isCorrect": not is_true, "feedback": false_fb}],
            answer={"kind": "choiceIndex", "value": "0" if is_true else "1", "tolerance": None, "sympy": None},
            feedback={"correct": ok, "incorrect": no}, hints=hints, explanation=explanation)

    def num(self, prompt, value, sympy, wrong, hints, explanation, ok="Correct!", no="Not quite.",
            tolerance=None, equation=None, plot=None):
        """wrong: list of (value, feedback)."""
        widget = _params(plot=plot, equation=equation, variable="x" if equation else None)
        return self._add(
            type="numericInput", prompt=prompt,
            answer={"kind": "number", "value": str(value), "tolerance": tolerance, "sympy": sympy},
            commonWrongAnswers=[{"value": str(v), "feedback": f} for v, f in wrong],
            feedback={"correct": ok, "incorrect": no}, hints=hints, explanation=explanation, widget=widget)

    def expr(self, prompt, value, sympy, wrong, hints, explanation, ok="Correct!", no="Not quite.",
             form=None, equation=None, plot=None):
        """Algebraic answer in SymPy syntax. form: factored | expanded | simplified."""
        widget = _params(plot=plot, form=form, equation=equation, variable="x" if equation else None)
        return self._add(
            type="expressionInput", prompt=prompt,
            answer={"kind": "expression", "value": value, "tolerance": None, "sympy": sympy},
            commonWrongAnswers=[{"value": v, "feedback": f} for v, f in wrong],
            feedback={"correct": ok, "incorrect": no}, hints=hints, explanation=explanation, widget=widget)

    def order(self, prompt, items, shown, hints, explanation, ok="That's the order.", no="Not yet."):
        """items: texts in the correct order. shown: the order to display them in, as indices into items."""
        if sorted(shown) != list(range(len(items))):
            raise ValueError("shown must be a permutation of item indices")
        choices = [{"text": items[i], "isCorrect": False, "feedback": ""} for i in shown]
        key = ",".join(str(shown.index(i)) for i in range(len(items)))
        return self._add(
            type="orderSteps", prompt=prompt, choices=choices,
            answer={"kind": "sequence", "value": key, "tolerance": None, "sympy": None},
            feedback={"correct": ok, "incorrect": no}, hints=hints, explanation=explanation)

    # ----- interactive widgets (verified by pipeline/widgets.py) -----

    def _widget(self, stype, prompt, params, answer, hints, explanation, ok, no):
        return self._add(
            type=stype, prompt=prompt, widget={"kind": stype, "params": json.dumps(params)},
            answer=answer, feedback={"correct": ok, "incorrect": no}, hints=hints, explanation=explanation)

    def plot_points(self, prompt, points, sympy, view, hints, explanation, snap=1, lines=None,
                    ok="Right where it belongs.", no="Not quite."):
        """Tap to place points. points: [(x, y), ...]; sympy recomputes them, e.g. "solve([...], [x, y])"."""
        params = {"mode": "points", "view": view, "count": len(points), "snap": snap, "lines": lines or []}
        value = "; ".join(f"({x}, {y})" for x, y in points)
        return self._widget("graphPlot", prompt, params,
                            {"kind": "point", "value": value, "tolerance": None, "sympy": sympy},
                            hints, explanation, ok, no)

    def plot_line(self, prompt, line, sympy, view, hints, explanation, snap=1, lines=None,
                  ok="That's the line.", no="Not quite."):
        """Drag two points to draw a line. line: SymPy in x, e.g. "2*x - 1"."""
        params = {"mode": "line", "view": view, "count": 2, "snap": snap, "lines": lines or []}
        return self._widget("graphPlot", prompt, params,
                            {"kind": "expression", "value": line, "tolerance": None, "sympy": sympy},
                            hints, explanation, ok, no)

    def slider(self, prompt, f, tex, sliders, key, targets, view, hints, explanation,
               ok="Bang on.", no="Not yet."):
        """sliders: [(name, min, max, step, start)]; key: {"a": 2, "b": 1}; targets: [(x, y)] the curve must hit."""
        params = {"f": f, "tex": tex, "view": view, "targets": [list(t) for t in targets],
                  "sliders": [{"name": n, "min": a, "max": b, "step": st, "start": s0} for n, a, b, st, s0 in sliders]}
        value = ", ".join(f"{k}={v}" for k, v in key.items())
        return self._widget("sliderExplore", prompt, params,
                            {"kind": "set", "value": value, "tolerance": None, "sympy": None},
                            hints, explanation, ok, no)

    def number_line(self, prompt, inequality, sympy, lo, hi, hints, explanation, step=1, variable="x",
                    ok="That's the solution set.", no="Not quite."):
        """inequality: the key as written, e.g. "x >= -2"; sympy: an inequality SymPy solves, e.g. "3*x + 1 >= -5"."""
        markers = 2 if inequality.count("<") + inequality.count(">") == 2 else 1
        params = {"min": lo, "max": hi, "step": step, "markers": markers, "variable": variable}
        return self._widget("numberLine", prompt, params,
                            {"kind": "set", "value": inequality, "tolerance": None, "sympy": sympy},
                            hints, explanation, ok, no)

    def match(self, prompt, pairs, shown, hints, explanation, sympy=None,
              ok="All matched.", no="Some pairs are off."):
        """pairs: [(left, right)] in partner order; shown: display order of the right column (indices into pairs).

        sympy: when the items have words in them, ([left values], [right values]) in partner order,
        each a SymPy expression or tuple saying what the item means.
        """
        if sorted(shown) != list(range(len(pairs))):
            raise ValueError("shown must be a permutation of pair indices")
        params = {"left": [a for a, _ in pairs], "right": [pairs[i][1] for i in shown]}
        key = ",".join(str(shown.index(i)) for i in range(len(pairs)))
        if sympy:
            sympy = f"[[{', '.join(sympy[0])}], [{', '.join(sympy[1][i] for i in shown)}]]"
        return self._widget("matchPairs", prompt, params,
                            {"kind": "sequence", "value": key, "tolerance": None, "sympy": sympy},
                            hints, explanation, ok, no)

    def blanks(self, prompt, template, tokens, key, hints, explanation, sympy=None,
               ok="Filled in right.", no="Not quite."):
        """template uses [] for blanks (outside $...$); key: index into tokens for each blank."""
        params = {"template": template, "tokens": tokens}
        return self._widget("fillBlanks", prompt, params,
                            {"kind": "sequence", "value": ",".join(map(str, key)), "tolerance": None, "sympy": sympy},
                            hints, explanation, ok, no)

    def to_dict(self) -> dict:
        return {"skillId": self.skill_id, "title": self.title, "objective": self.objective,
                "source": self.source, "steps": self.steps}
