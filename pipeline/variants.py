"""Generate practice-problem pools (20 per skill, difficulty 1-5) with Claude Haiku.

Usage (from the repo root, venv active):
    python pipeline/variants.py --skill two-step-equations
    python pipeline/variants.py --first 5 --seed-deepmind

Writes content/problems/<skill>.json, then run `python pipeline/verify.py --problems`.
--seed-deepmind uses DeepMind's mathematics_dataset generator (Apache-2.0,
`pip install mathematics_dataset`) to supply example numbers when a module fits.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys

import anthropic

from common import ANSWER_CONVENTIONS, PROBLEMS, generation_schema, load_skills, write_json

MODEL = "claude-haiku-5-5"
PER_SKILL = 20

# Skill -> mathematics_dataset module, where one fits.
DEEPMIND_MODULES = {
    "integers-add-subtract": "arithmetic__add_or_sub",
    "integers-multiply-divide": "arithmetic__mul_div_multiple",
    "order-of-operations": "arithmetic__mixed",
    "fractions-operations": "arithmetic__add_sub_multiple",
    "one-step-add-subtract": "algebra__linear_1d",
    "one-step-multiply-divide": "algebra__linear_1d",
    "two-step-equations": "algebra__linear_1d",
    "multi-step-equations": "algebra__linear_1d",
    "variables-both-sides": "algebra__linear_1d",
    "systems-by-substitution": "algebra__linear_2d",
    "systems-by-elimination": "algebra__linear_2d",
}


def problem_pool_schema() -> dict:
    step = copy.deepcopy(generation_schema()["properties"]["steps"]["items"])
    step["properties"]["type"]["enum"] = ["multipleChoice", "numericInput", "expressionInput", "trueFalse"]
    problem = {
        "type": "object",
        "additionalProperties": False,
        "required": ["id", "skillId", "difficulty", "step"],
        "properties": {
            "id": {"type": "string"},
            "skillId": {"type": "string"},
            "difficulty": {"type": "integer", "enum": [1, 2, 3, 4, 5]},
            "step": step,
        },
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["problems"],
        "properties": {"problems": {"type": "array", "items": problem}},
    }


def deepmind_examples(skill_id: str, n: int = 8) -> list[str]:
    module = DEEPMIND_MODULES.get(skill_id)
    if not module:
        return []
    try:
        from mathematics_dataset import generate  # type: ignore[import-not-found]
    except ImportError:
        print("  mathematics_dataset not installed; skipping seeds")
        return []
    gens = generate.filtered_modules.get("train-easy", {}) if hasattr(generate, "filtered_modules") else {}
    fn = gens.get(module)
    if fn is None:
        generate.init_modules(train_split=True)
        fn = generate.filtered_modules["train-easy"].get(module)
    if fn is None:
        return []
    out = []
    for _ in range(n):
        problem = fn()
        out.append(f"{problem.question} -> {problem.answer}")
    return out


SYSTEM = f"""\
You write practice problems for Axiom, a math-learning app. Output JSON with a "problems" array.
Each problem is one gradable step (multipleChoice, numericInput, expressionInput or trueFalse) with
a concise prompt, specific feedback, exactly 2 hints (nudge, then nearly the answer), 1-3
commonWrongAnswers, and a short explanation. Problem ids are "<skillId>-p01" ... and step ids
equal the problem id. Spread difficulty evenly from 1 (one move, small whole numbers) to 5
(several moves, negatives and fractions). All content original; KaTeX-compatible LaTeX in $...$.

{ANSWER_CONVENTIONS}
"""


def generate_pool(client: anthropic.Anthropic, skill: dict, seeds: list[str]) -> list[dict]:
    seed_text = ("\nExample numbers you may adapt (from DeepMind mathematics_dataset):\n" + "\n".join(seeds)) if seeds else ""
    message = client.messages.create(
        model=MODEL,
        max_tokens=32000,
        system=[{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": f"Write {PER_SKILL} problems for skill `{skill['id']}`: {skill['name']}.{seed_text}"}],
        output_config={"format": {"type": "json_schema", "schema": problem_pool_schema()}},
    )
    if message.stop_reason in ("refusal", "max_tokens"):
        raise RuntimeError(f"stop_reason {message.stop_reason}")
    text = next(b.text for b in message.content if b.type == "text")
    return json.loads(text)["problems"]


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--skill", action="append")
    g.add_argument("--first", type=int)
    g.add_argument("--all", action="store_true")
    ap.add_argument("--seed-deepmind", action="store_true")
    args = ap.parse_args()

    skills = load_skills()
    ordered = [skills["by_id"][sid] for u in skills["units"] for sid in u["skills"]]
    targets = [skills["by_id"][s] for s in args.skill] if args.skill else ordered[: args.first] if args.first else ordered

    client = anthropic.Anthropic()
    failed = 0
    for skill in targets:
        print(f"Problems for {skill['id']}...")
        seeds = deepmind_examples(skill["id"]) if args.seed_deepmind else []
        try:
            problems = generate_pool(client, skill, seeds)
        except (anthropic.APIStatusError, RuntimeError, json.JSONDecodeError) as exc:
            print(f"  failed: {exc}")
            failed += 1
            continue
        for p in problems:
            p["skillId"] = skill["id"]
        write_json(PROBLEMS / f"{skill['id']}.json", {"skillId": skill["id"], "problems": problems})
    print("Next: python pipeline/verify.py --problems")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
