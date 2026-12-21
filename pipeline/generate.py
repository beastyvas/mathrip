"""Generate Axiom lessons with Claude using structured outputs.

Usage (PowerShell or bash, from the repo root, venv active):
    python pipeline/generate.py --skill two-step-equations
    python pipeline/generate.py --first 5
    python pipeline/generate.py --all --batch      # Message Batches API, 50% cheaper

Auth: reads ANTHROPIC_API_KEY (or an `ant auth login` profile). Output goes to
pipeline/drafts/<skill>.json; run verify.py to check and promote to /content.
"""
from __future__ import annotations

import argparse
import json
import sys
import time

import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

from common import ANSWER_CONVENTIONS, PIPELINE, WIDGET_SPECS, generation_schema, load_skills, write_json

MODEL = "claude-sonnet-5-5"
MAX_TOKENS = 16000
DRAFTS = PIPELINE / "drafts"

SYSTEM_PROMPT = f"""\
You write short, problem-first interactive math lessons for Axiom, a personal \
math-learning app used on an iPhone. Output one lesson as JSON matching the schema.

Lesson rules:
- Open with an intuition puzzle the learner can try before any explanation.
- One idea per step. Explainer steps are 60 words or fewer.
- 8-15 steps in total; at least 60% of steps are interactive (not explainer).
- Give specific feedback for every wrong path: each wrong multipleChoice choice gets its own feedback, \
and every gradable step has 1-3 commonWrongAnswers describing the likely mistake.
- Exactly 2 hints per gradable step, going from a nudge to almost the answer. Explainers have [] hints.
- End with 2 transfer problems that use the idea in a new context.
- Math in prompts uses $...$ inline or $$...$$ display, KaTeX-compatible LaTeX only \
(no \\begin{{align}}, no custom macros).
- Step types: explainer, multipleChoice, numericInput, expressionInput, trueFalse, orderSteps, and the \
interactive widgets graphPlot, sliderExplore, numberLine, matchPairs, fillBlanks. Use 1-2 widget steps \
when the idea is visual (graphing, inequalities, matching equivalent forms). See WIDGETS below.
- All content is original. Do not copy or imitate any commercial learning product's content, names, \
characters or branding.
- Step ids are "<skillId>-s01", "<skillId>-s02", ...
- source: {{"title": "Original lesson (Axiom)", "url": "", "license": "Original", "adapted": false}} \
unless you adapt a named openly licensed source.

{ANSWER_CONVENTIONS}

{WIDGET_SPECS}
"""


def user_prompt(skill: dict, skills: dict) -> str:
    prereqs = [skills["by_id"][p]["name"] for p in skill.get("prerequisites", [])]
    return (
        f"Write the lesson for skill id `{skill['id']}`: {skill['name']}.\n"
        f"Common Core: {skill.get('ccss') or 'n/a'}.\n"
        f"The learner already knows: {', '.join(prereqs) or 'basic arithmetic'}."
    )


def request_params(skill: dict, skills: dict) -> dict:
    return {
        "model": MODEL,
        "max_tokens": MAX_TOKENS,
        # System prompt is identical for every skill, so it is cached across calls.
        "system": [{"type": "text", "text": SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": user_prompt(skill, skills)}],
        "output_config": {"format": {"type": "json_schema", "schema": generation_schema()}},
    }


def parse_lesson(message) -> dict:
    if message.stop_reason == "refusal":
        raise RuntimeError(f"model refused: {message.stop_details}")
    if message.stop_reason == "max_tokens":
        raise RuntimeError("hit max_tokens; lesson truncated")
    text = next(b.text for b in message.content if b.type == "text")
    return json.loads(text)


def generate_one(client: anthropic.Anthropic, skill: dict, skills: dict) -> dict:
    # Server-side refusal fallback (opt-in, beta): routes declined requests to a fallback model.
    message = client.beta.messages.create(
        **request_params(skill, skills),
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    return parse_lesson(message)


def generate_batch(client: anthropic.Anthropic, targets: list[dict], skills: dict) -> dict[str, dict]:
    batch = client.messages.batches.create(
        requests=[
            Request(custom_id=s["id"], params=MessageCreateParamsNonStreaming(**request_params(s, skills)))
            for s in targets
        ]
    )
    print(f"Batch {batch.id} submitted ({len(targets)} lessons). Polling every 60s...")
    while True:
        batch = client.messages.batches.retrieve(batch.id)
        if batch.processing_status == "ended":
            break
        print(f"  {batch.processing_status}: {batch.request_counts.processing} processing")
        time.sleep(60)
    out: dict[str, dict] = {}
    for result in client.messages.batches.results(batch.id):
        if result.result.type == "succeeded":
            try:
                out[result.custom_id] = parse_lesson(result.result.message)
            except Exception as exc:  # noqa: BLE001 - report and continue
                print(f"  {result.custom_id}: {exc}")
        else:
            print(f"  {result.custom_id}: {result.result.type}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--skill", action="append", help="skill id (repeatable)")
    g.add_argument("--first", type=int, help="first N skills in course order")
    g.add_argument("--all", action="store_true")
    ap.add_argument("--batch", action="store_true", help="use the Message Batches API")
    args = ap.parse_args()

    skills = load_skills()
    ordered = [skills["by_id"][sid] for u in skills["units"] for sid in u["skills"]]
    if args.skill:
        targets = [skills["by_id"][s] for s in args.skill]
    elif args.first:
        targets = ordered[: args.first]
    else:
        targets = ordered

    client = anthropic.Anthropic()
    if args.batch:
        results = generate_batch(client, targets, skills)
    else:
        results = {}
        for s in targets:
            print(f"Generating {s['id']}...")
            try:
                results[s["id"]] = generate_one(client, s, skills)
            except anthropic.APIStatusError as exc:
                print(f"  API error {exc.status_code}: {exc.message}")
            except (RuntimeError, json.JSONDecodeError) as exc:
                print(f"  {exc}")

    for sid, lesson in results.items():
        write_json(DRAFTS / f"{sid}.json", lesson)
    print(f"Wrote {len(results)}/{len(targets)} drafts to {DRAFTS}. Next: python pipeline/verify.py --drafts")
    return 0 if len(results) == len(targets) else 1


if __name__ == "__main__":
    sys.exit(main())
