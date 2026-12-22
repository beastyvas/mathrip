"""Shared helpers for the Axiom content pipeline (Windows and Linux friendly)."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PIPELINE = ROOT / "pipeline"
CONTENT = ROOT / "content"
SCHEMA_PATH = ROOT / "schema" / "lesson.schema.json"
REVIEW_QUEUE = PIPELINE / "review_queue"
PROBLEMS = CONTENT / "problems"


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def generation_schema() -> dict:
    """The lesson schema minus pipeline-owned fields, for structured outputs."""
    schema = copy.deepcopy(load_schema())
    schema.pop("$schema", None)
    schema.pop("$id", None)
    schema["properties"].pop("verified", None)
    schema["properties"]["steps"]["items"]["properties"].pop("visual", None)
    return schema


def load_skills() -> dict:
    data = yaml.safe_load((PIPELINE / "skills.yaml").read_text(encoding="utf-8"))
    data["by_id"] = {s["id"]: s for s in data["skills"]}
    return data


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# Answer conventions shared by the generator prompt, verify.py and the app graders.
ANSWER_CONVENTIONS = """\
Answer conventions (answer.kind -> answer.value):
- none: explainer steps. value "", sympy null.
- choiceIndex: multipleChoice and trueFalse. value is the 0-based index of the single correct choice as a string ("2"). For trueFalse, choices are exactly [{"text":"True"},{"text":"False"}].
- number: numericInput. value is a plain number or fraction string ("-7", "0.75", "3/4"). tolerance is the allowed absolute error (null means exact).
- expression: expressionInput. value is the answer in SymPy syntax with explicit * ("2*x + 6"). If a specific form is required, put "form:factored|expanded|simplified" in widget.params as {"form": "..."}.
- sequence: orderSteps. value is the correct order of choice indices, comma separated ("2,0,1"). Choices hold the items.
- point: value "(x, y)".
- set: value is comma-separated numbers or a SymPy interval ("Interval.open(3, oo)").
sympy: for number/expression answers, a SymPy expression that independently produces the answer (for an equation step, "solve(Eq(2*x+3, 11), x)"), else null.
commonWrongAnswers.value uses the same format as answer.value.
widget.params is a JSON string. For a step whose prompt is an equation, include {"equation": "Eq(2*x+3, 11)", "variable": "x"} so the verifier can re-solve it.
"""


# Kept in step with src/content/widgets.ts (app) and pipeline/widgets.py (verifier).
WIDGET_SPECS = """\
WIDGETS. A widget step has widget = {"kind": <same as the step type>, "params": <JSON string>}, \
choices null, commonWrongAnswers null, and 2 hints. All coordinates are numbers; view ranges are [min, max].

graphPlot, place points: params {"mode": "points", "view": {"x": [-5, 5], "y": [-5, 5]}, "count": 1, "snap": 1, \
"lines": [{"sympy": "x + 2", "tex": "y = x + 2"}]} ("lines" are optional dashed reference lines). \
answer {"kind": "point", "value": "(1, 3)" (several: "(1, 3); (2, 5)"), "sympy": an independent SymPy \
computation of the same point(s), e.g. "solve([y - (x + 2), y - (-2*x + 5)], [x, y])"}. Points must be on \
the snap grid and inside the view.

graphPlot, draw a line: params {"mode": "line", "view": ..., "snap": 1}. The learner drags two dots. \
answer {"kind": "expression", "value": "2*x + 1", "sympy": e.g. "interpolate([(0, 1), (1, 3)], x)"}. \
The line must pass through at least two grid points in view.

sliderExplore: params {"f": "m*x + b", "tex": "y = {m}x + {b}" ({name} is replaced by the slider value), \
"sliders": [{"name": "m", "min": -4, "max": 4, "step": 1, "start": 1}, ...] (1-3 sliders), "view": ..., \
"targets": [[0, -1], [2, 3]]}. The targets must pin down exactly one setting of the sliders, which must \
not be the start values. answer {"kind": "set", "value": "m=2, b=-1", "sympy": null}.

numberLine: params {"min": -6, "max": 6, "step": 1, "markers": 1 or 2, "variable": "x"}. answer \
{"kind": "set", "value": "x <= -3" or "1 <= x < 5", "sympy": the inequality to solve, e.g. "3 - 2*x >= 9" \
or "(x - 2 >= -1) & (x - 2 < 3)"}. Endpoints on the grid; markers = number of finite endpoints.

matchPairs: params {"left": ["$3x + 2x$", ...], "right": ["$3x + 3$", "$5x$", ...]} (2-6 each, the right \
column shuffled). answer {"kind": "sequence", "value": "1,0,3,2"}: for each left item, the index of its \
partner on the right. If every item is pure $math$, pairs are checked for equivalence; otherwise give \
"sympy" as a value for every item: "[[left values], [right values in the order shown]]".

fillBlanks: params {"template": "$3(x + 4) =$ [] $x \\\\, +$ []", "tokens": ["$3$", "$4$", "$12$", "$7$"]} \
([] marks a blank, never inside $...$; include at least one spare token). answer {"kind": "sequence", \
"value": "0,2"}: the token index for each blank. The filled template must be an identity, and no other \
choice of tokens may also make it true.
"""
