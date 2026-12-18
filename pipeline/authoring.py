"""Helpers for hand-authoring lessons in Python (used when writing lessons without the API).

Each helper returns one step dict matching schema/lesson.schema.json.
"""
from __future__ import annotations

import json

ORIGINAL = {"title": "Original lesson (Axiom)", "url": "", "license": "Original", "adapted": False}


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

    def mc(self, prompt, choices, correct, hints, explanation, ok="Yes!", no="Not quite.", sympy=None):
        """choices: list of (text, feedback)."""
        return self._add(
            type="multipleChoice", prompt=prompt,
            choices=[{"text": t, "isCorrect": i == correct, "feedback": f} for i, (t, f) in enumerate(choices)],
            answer={"kind": "choiceIndex", "value": str(correct), "tolerance": None, "sympy": sympy},
            feedback={"correct": ok, "incorrect": no}, hints=hints, explanation=explanation)

    def tf(self, prompt, is_true, true_fb, false_fb, hints, explanation, ok="Right.", no="Not quite."):
        return self._add(
            type="trueFalse", prompt=prompt,
            choices=[{"text": "True", "isCorrect": is_true, "feedback": true_fb},
                     {"text": "False", "isCorrect": not is_true, "feedback": false_fb}],
            answer={"kind": "choiceIndex", "value": "0" if is_true else "1", "tolerance": None, "sympy": None},
            feedback={"correct": ok, "incorrect": no}, hints=hints, explanation=explanation)

    def num(self, prompt, value, sympy, wrong, hints, explanation, ok="Correct!", no="Not quite.",
            tolerance=None, equation=None):
        """wrong: list of (value, feedback)."""
        widget = None
        if equation:
            widget = {"kind": "equation", "params": json.dumps({"equation": equation, "variable": "x"})}
        return self._add(
            type="numericInput", prompt=prompt,
            answer={"kind": "number", "value": str(value), "tolerance": tolerance, "sympy": sympy},
            commonWrongAnswers=[{"value": str(v), "feedback": f} for v, f in wrong],
            feedback={"correct": ok, "incorrect": no}, hints=hints, explanation=explanation, widget=widget)

    def expr(self, prompt, value, sympy, wrong, hints, explanation, ok="Correct!", no="Not quite.",
             form=None, equation=None):
        """Algebraic answer in SymPy syntax. form: factored | expanded | simplified."""
        params = {}
        if form:
            params["form"] = form
        if equation:
            params.update({"equation": equation, "variable": "x"})
        widget = {"kind": "form" if form else "equation", "params": json.dumps(params)} if params else None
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

    def to_dict(self) -> dict:
        return {"skillId": self.skill_id, "title": self.title, "objective": self.objective,
                "source": self.source, "steps": self.steps}
