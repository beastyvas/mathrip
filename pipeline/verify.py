"""Verify Axiom lessons with SymPy + KaTeX, mark verified, write a report.

Usage (from the repo root, venv active):
    python pipeline/verify.py              # re-verify everything in /content
    python pipeline/verify.py --drafts     # verify pipeline/drafts/*.json and promote to /content
    python pipeline/verify.py --problems   # also verify /content/problems/*.json (practice pools)

KaTeX checks need `npm install` at the repo root first (uses the app's katex package).
Exit code is non-zero if anything failed.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import jsonschema
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

import visuals  # noqa: E402
import widgets  # noqa: E402
from common import CONTENT, PIPELINE, PROBLEMS, REVIEW_QUEUE, ROOT, load_schema, load_skills, write_json

TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)
GRADABLE = {"multipleChoice", "numericInput", "expressionInput", "trueFalse", "orderSteps"} | widgets.KINDS
RANDOM_POINTS = 10
REL_TOL = 1e-6


def parse(s: str) -> sp.Basic:
    s = s.strip().replace("−", "-").replace("×", "*").replace("÷", "/")
    return parse_expr(s, transformations=TRANSFORMS, evaluate=True)


def single_value(v: sp.Basic | list | dict) -> sp.Basic:
    """Unwrap the result of solve(...) into one value."""
    if isinstance(v, dict):
        v = list(v.values())
    if isinstance(v, (list, tuple, sp.FiniteSet)):
        items = list(v)
        if len(items) != 1:
            raise ValueError(f"expected exactly one solution, got {items}")
        return single_value(items[0])
    return v


def equivalent(a: sp.Basic, b: sp.Basic) -> bool:
    """Symbolic check first, then RANDOM_POINTS numeric evaluations on [-5, 5]."""
    try:
        if sp.simplify(a - b) == 0:
            return True
    except Exception:  # noqa: BLE001
        pass
    syms = sorted((a.free_symbols | b.free_symbols), key=str)
    if not syms:
        try:
            fa, fb = complex(sp.N(a)), complex(sp.N(b))
        except (TypeError, ValueError):
            return False
        return abs(fa - fb) <= REL_TOL * max(1.0, abs(fa), abs(fb))
    rng = random.Random(42)
    checked = 0
    for _ in range(RANDOM_POINTS * 5):
        point = {s: rng.uniform(-5, 5) for s in syms}
        try:
            fa, fb = complex(sp.N(a.subs(point))), complex(sp.N(b.subs(point)))
        except (TypeError, ValueError, ZeroDivisionError):
            continue
        if not all(map(lambda z: abs(z) < 1e12, (fa, fb))):
            continue
        if abs(fa - fb) > REL_TOL * max(1.0, abs(fa), abs(fb)):
            return False
        checked += 1
        if checked >= RANDOM_POINTS:
            return True
    return checked > 0


def strip_math(text: str) -> str:
    """'$x = 4$' -> 'x = 4' so choice text can be compared to the key."""
    t = text.strip().strip("$").strip()
    t = re.sub(r"\\(?:,|;|!| )", "", t)
    t = t.replace("\\cdot", "*").replace("\\times", "*").replace("\\div", "/")
    t = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", t)
    t = t.replace("{", "(").replace("}", ")").replace("\\left", "").replace("\\right", "")
    t = re.sub(r"(?<![a-zA-Z])([xy])\s*\(", r"\1*(", t)  # x(x + 3) is a product, not a function call
    if "=" in t:  # "x = 4" -> "4"
        lhs, rhs = t.rsplit("=", 1)
        if re.fullmatch(r"\s*[a-zA-Z]\s*", lhs):
            t = rhs
    return t


def try_parse(text: str) -> sp.Expr | None:
    """Parse a choice as math only if it is wholly $...$ or a bare number."""
    t = text.strip()
    whole_math = t.startswith("$") and t.endswith("$") and t.count("$") in (2, 4)
    if not whole_math and not re.fullmatch(r"-?\d+(\.\d+)?(/\d+)?", t):
        return None
    try:
        v = parse(strip_math(t))
    except Exception:  # noqa: BLE001
        return None
    return v if isinstance(v, sp.Expr) else None


MATH_RE = re.compile(r"\$\$(.+?)\$\$|(?<![\\$])\$(?!\$)(.+?)(?<!\\)\$", re.S)


def math_segments(text: str) -> list[tuple[str, bool]]:
    out = []
    for m in MATH_RE.finditer(text):
        if m.group(1) is not None:
            out.append((m.group(1), True))
        else:
            out.append((m.group(2), False))
    return out


@dataclass
class Result:
    name: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    katex: list[tuple[str, str, bool]] = field(default_factory=list)  # (where, tex, display)

    @property
    def ok(self) -> bool:
        return not self.errors


def collect_text(step: dict) -> list[tuple[str, str]]:
    sid = step["id"]
    texts = [(f"{sid}.prompt", step["prompt"]), (f"{sid}.explanation", step["explanation"])]
    texts += [(f"{sid}.feedback.{k}", v) for k, v in step["feedback"].items()]
    texts += [(f"{sid}.hints[{i}]", h) for i, h in enumerate(step["hints"])]
    for i, c in enumerate(step.get("choices") or []):
        texts += [(f"{sid}.choices[{i}].text", c["text"]), (f"{sid}.choices[{i}].feedback", c["feedback"])]
    for i, w in enumerate(step.get("commonWrongAnswers") or []):
        texts.append((f"{sid}.commonWrongAnswers[{i}].feedback", w["feedback"]))
    return texts


def key_value(step: dict) -> sp.Basic:
    ans = step["answer"]
    return parse(ans["value"])


def check_step(step: dict, res: Result) -> None:
    sid, kind, stype = step["id"], step["answer"]["kind"], step["type"]
    ans = step["answer"]
    choices = step.get("choices") or []
    params = {}
    if step.get("widget") and step["widget"].get("params"):
        try:
            params = json.loads(step["widget"]["params"])
        except json.JSONDecodeError as exc:
            res.errors.append(f"{sid}: widget.params is not JSON ({exc})")

    if stype == "explainer":
        words = len(re.sub(r"\$[^$]*\$", "M", step["prompt"]).split())
        if words > 60:
            res.warnings.append(f"{sid}: explainer has {words} words (max 60)")
        if kind != "none":
            res.errors.append(f"{sid}: explainer must have answer.kind none")
        return

    if stype in GRADABLE and len(step["hints"]) != 2:
        res.warnings.append(f"{sid}: has {len(step['hints'])} hints (want 2)")
    if stype in GRADABLE and not (1 <= len(step.get("commonWrongAnswers") or []) <= 3) and stype not in {"multipleChoice", "trueFalse", "orderSteps"} | widgets.KINDS:
        res.warnings.append(f"{sid}: wants 1-3 commonWrongAnswers")

    if stype in {"multipleChoice", "trueFalse"}:
        if kind != "choiceIndex":
            res.errors.append(f"{sid}: {stype} needs answer.kind choiceIndex")
            return
        correct = [i for i, c in enumerate(choices) if c["isCorrect"]]
        if len(correct) != 1:
            res.errors.append(f"{sid}: needs exactly one correct choice, has {len(correct)}")
            return
        if str(correct[0]) != ans["value"].strip():
            res.errors.append(f"{sid}: answer.value {ans['value']} != correct choice index {correct[0]}")
        if stype == "trueFalse" and [c["text"] for c in choices] != ["True", "False"]:
            res.errors.append(f"{sid}: trueFalse choices must be exactly True, False")
        key = try_parse(choices[correct[0]]["text"])
        if key is not None:
            for i, c in enumerate(choices):
                if i == correct[0]:
                    continue
                other = try_parse(c["text"])
                if other is not None and equivalent(key, other):
                    res.errors.append(f"{sid}: distractor {i} ({c['text']!r}) is equivalent to the key")
            if ans.get("sympy"):
                _check_against_sympy(sid, key, ans["sympy"], res)
        return

    if stype in widgets.KINDS:
        errs, katex = widgets.check(step, parse, equivalent)
        res.errors += errs
        res.katex += katex
        return

    if stype == "orderSteps":
        try:
            order = [int(x) for x in ans["value"].split(",")]
        except ValueError:
            res.errors.append(f"{sid}: sequence value must be comma-separated indices")
            return
        if sorted(order) != list(range(len(choices))):
            res.errors.append(f"{sid}: sequence {order} is not a permutation of {len(choices)} choices")
        return

    if kind not in {"number", "expression"}:
        res.errors.append(f"{sid}: {stype} cannot use answer.kind {kind} yet")
        return
    try:
        key = key_value(step)
    except Exception as exc:  # noqa: BLE001
        res.errors.append(f"{sid}: cannot parse answer.value {ans['value']!r}: {exc}")
        return
    if kind == "number" and key.free_symbols:
        res.errors.append(f"{sid}: number answer has variables: {ans['value']}")
    tol = ans.get("tolerance")

    def matches(a: sp.Basic, b: sp.Basic) -> bool:
        if kind == "number" and tol:
            return abs(float(a) - float(b)) <= tol + 1e-12
        return equivalent(a, b)

    if ans.get("sympy"):
        _check_against_sympy(sid, key, ans["sympy"], res, matches)
    elif kind == "number":
        res.warnings.append(f"{sid}: no answer.sympy; only self-consistency checked")
    if "equation" in params:
        try:
            var = sp.Symbol(params.get("variable", "x"))
            sol = single_value(sp.solve(parse(params["equation"]), var))
            if not matches(key, sol):
                res.errors.append(f"{sid}: re-solving {params['equation']} gives {sol}, key is {key}")
        except Exception as exc:  # noqa: BLE001
            res.errors.append(f"{sid}: cannot re-solve widget equation: {exc}")
    for w in step.get("commonWrongAnswers") or []:
        try:
            if matches(key, parse(w["value"])):
                res.errors.append(f"{sid}: commonWrongAnswer {w['value']!r} equals the key")
        except Exception as exc:  # noqa: BLE001
            res.errors.append(f"{sid}: cannot parse commonWrongAnswer {w['value']!r}: {exc}")


def _check_against_sympy(sid, key, expr, res, matches=equivalent) -> None:
    try:
        independent = single_value(parse(expr))
    except Exception as exc:  # noqa: BLE001
        res.errors.append(f"{sid}: answer.sympy {expr!r} failed: {exc}")
        return
    if not matches(key, independent):
        res.errors.append(f"{sid}: key {key} != answer.sympy result {independent}")


def check_lesson(lesson: dict, name: str, validator, skill_ids: set[str]) -> Result:
    res = Result(name)
    errors = sorted(validator.iter_errors(lesson), key=lambda e: list(e.path))
    for e in errors:
        res.errors.append(f"schema: {'/'.join(map(str, e.path))}: {e.message}")
    if errors:
        return res
    if lesson["skillId"] not in skill_ids:
        res.errors.append(f"unknown skillId {lesson['skillId']}")
    steps = lesson["steps"]
    if not 8 <= len(steps) <= 15:
        res.warnings.append(f"{len(steps)} steps (want 8-15)")
    interactive = sum(s["type"] != "explainer" for s in steps)
    if interactive < 0.6 * len(steps):
        res.warnings.append(f"only {interactive}/{len(steps)} interactive steps (want >= 60%)")
    if len({s["id"] for s in steps}) != len(steps):
        res.errors.append("duplicate step ids")
    for step in steps:
        check_step(step, res)
        attach_visual(step, lesson["skillId"], res)
        for where, text in collect_text(step):
            singles = text.replace("\\$", "").replace("$$", "").count("$")
            if text.replace("\\$", "").count("$$") % 2 or singles % 2:
                res.errors.append(f"{where}: unbalanced $ delimiters")
            res.katex += [(where, tex, disp) for tex, disp in math_segments(text)]
    return res


def attach_visual(step: dict, skill_id: str, res: Result) -> None:
    """Derive the step's picture from its SymPy answer and check it lands on the answer."""
    if step["type"] in widgets.KINDS:  # the step is its own picture
        step.pop("visual", None)
        return
    v = visuals.derive(step, skill_id)
    if v:
        step["visual"] = v
    else:
        step.pop("visual", None)
    res.errors += visuals.check(step)
    if v and v["kind"] == "exprSteps":
        res.katex += [(f"{step['id']}.visual", t, False) for t in v["params"]["steps"]]
    if v and v["kind"] == "algebraSteps":
        for line in v["params"]["lines"]:
            res.katex.append((f"{step['id']}.visual", line["tex"], False))
            res.katex += [(f"{step['id']}.visual", tex, disp) for tex, disp in math_segments(line["note"])]
    if v and v["kind"] == "polyArea":
        p = v["params"]
        res.katex += [(f"{step['id']}.visual", t, False) for t in p["rows"] + p["cols"] + sum(p["cells"], [])]
        res.katex += [(f"{step['id']}.visual", tex, disp) for n in p["notes"] for tex, disp in math_segments(n)]
    if v and v["kind"] == "graph":
        for f in v["params"]["frames"]:
            res.katex += [(f"{step['id']}.visual", tex, disp) for tex, disp in math_segments(f["note"])]
        res.katex += [(f"{step['id']}.visual", ln["tex"], False) for ln in v["params"]["lines"] + v["params"].get("curves", [])]


def check_problem(problem: dict, name: str, res: Result) -> None:
    step = problem["step"]
    check_step(step, res)
    attach_visual(step, problem["skillId"], res)
    for where, text in collect_text(step):
        res.katex += [(where, tex, disp) for tex, disp in math_segments(text)]


def run_katex(results: list[Result]) -> None:
    items = [{"i": i, "j": j, "tex": tex, "display": disp}
             for i, r in enumerate(results) for j, (_, tex, disp) in enumerate(r.katex)]
    if not items:
        return
    script = PIPELINE / "katex_check.mjs"
    try:
        proc = subprocess.run(["node", str(script)], input=json.dumps(items), capture_output=True,
                              text=True, encoding="utf-8", cwd=ROOT, check=False)
    except FileNotFoundError:
        for r in results:
            r.errors.append("node not found; cannot run KaTeX checks")
        return
    if proc.returncode != 0 and not proc.stdout.strip():
        for r in results:
            r.errors.append(f"KaTeX check failed to run: {proc.stderr.strip()[:300]}")
        return
    for fail in json.loads(proc.stdout or "[]"):
        r = results[fail["i"]]
        where, tex, _ = r.katex[fail["j"]]
        r.errors.append(f"{where}: KaTeX error in {tex!r}: {fail['error']}")


def build_course(skills: dict, verified_ids: set[str], review_ids: set[str] | None = None) -> dict:
    review_ids = review_ids or set()
    return {
        "courses": skills["courses"],
        "units": [
            {"id": u["id"], "course": u["course"], "title": u["title"], "skills": u["skills"]}
            for u in skills["units"]
        ],
        "skills": [
            {"id": s["id"], "name": s["name"], "prerequisites": s.get("prerequisites", []),
             "ccss": s.get("ccss"), "hasLesson": s["id"] in verified_ids,
             "hasReview": s["id"] in review_ids}
            for s in skills["skills"]
        ],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--drafts", action="store_true", help="verify pipeline/drafts and promote passes")
    ap.add_argument("--problems", action="store_true", help="also verify content/problems")
    args = ap.parse_args()

    skills = load_skills()
    skill_ids = set(skills["by_id"])
    schema = load_schema()
    validator = jsonschema.Draft202012Validator(schema)

    src = PIPELINE / "drafts" if args.drafts else CONTENT
    files = sorted(p for p in src.glob("*.json") if p.name != "course.json")
    lessons = [(p, json.loads(p.read_text(encoding="utf-8"))) for p in files]
    results = [check_lesson(lesson, p.stem, validator, skill_ids) for p, lesson in lessons]

    problem_files = sorted(PROBLEMS.glob("*.json")) if args.problems else []
    problem_results: list[Result] = []
    pools = {p: json.loads(p.read_text(encoding="utf-8")) for p in problem_files}
    for p, pool in pools.items():
        for prob in pool["problems"]:
            r = Result(f"{p.stem}/{prob['id']}")
            check_problem(prob, prob["id"], r)
            if prob.get("skillId") not in skill_ids:
                r.errors.append(f"unknown skillId {prob.get('skillId')!r}")
            problem_results.append(r)

    run_katex(results + problem_results)

    REVIEW_QUEUE.mkdir(parents=True, exist_ok=True)
    lines = ["# Verification report", ""]
    for (path, lesson), r in zip(lessons, results):
        lesson["verified"] = r.ok
        status = "PASS" if r.ok else "FAIL"
        gradable = sum(s["type"] in GRADABLE for s in lesson.get("steps", []))
        lines.append(f"## {status} {r.name} ({len(lesson.get('steps', []))} steps, {gradable} gradable, {len(r.katex)} math strings)")
        lines += [f"- ERROR {e}" for e in r.errors] + [f"- warn {w}" for w in r.warnings] + [""]
        if r.ok:
            write_json(CONTENT / f"{path.stem}.json", lesson)
            (REVIEW_QUEUE / f"{path.stem}.json").unlink(missing_ok=True)
        else:
            if path.parent == CONTENT:
                write_json(path, lesson)
            shutil.copy(path, REVIEW_QUEUE / path.name)

    if problem_results:
        bad = [r for r in problem_results if not r.ok]
        lines.append(f"## Problems: {len(problem_results) - len(bad)}/{len(problem_results)} pass")
        for r in bad:
            lines += [f"- ERROR {r.name}: {e}" for e in r.errors]
        lines.append("")
        by_file: dict[str, set[str]] = {}
        for r in problem_results:
            if r.ok:
                by_file.setdefault(r.name.split("/")[0], set()).add(r.name.split("/")[1])
        for p, pool in pools.items():
            for prob in pool["problems"]:
                prob["verified"] = prob["id"] in by_file.get(p.stem, set())
            write_json(p, pool)

    verified = {json.loads(p.read_text(encoding="utf-8"))["skillId"]
                for p in CONTENT.glob("*.json") if p.name != "course.json"
                and json.loads(p.read_text(encoding="utf-8")).get("verified")}
    review_file = PROBLEMS / "review.json"
    review_ids = set()
    if review_file.exists():
        review_ids = {p["skillId"] for p in json.loads(review_file.read_text(encoding="utf-8"))["problems"]
                      if p.get("verified")}
    write_json(CONTENT / "course.json", build_course(skills, verified, review_ids))

    passed = sum(r.ok for r in results)
    lines.insert(2, f"Lessons: {passed}/{len(results)} verified.\n")
    report = "\n".join(lines)
    (PIPELINE / "reports").mkdir(exist_ok=True)
    (PIPELINE / "reports" / "verification.md").write_text(report, encoding="utf-8")
    print(report)
    all_ok = passed == len(results) and all(r.ok for r in problem_results)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
