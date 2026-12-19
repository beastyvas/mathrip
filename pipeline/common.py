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
