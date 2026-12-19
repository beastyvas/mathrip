# Axiom

A personal, offline-first math learning app (PWA) for the iPhone home screen. Short, problem-first lessons with instant feedback and hints. Pre-algebra first, calculus eventually.

See `CLAUDE.md` for the project rules.

## App

```
npm install
npm run dev          # open the printed Network URL on your phone (same Wi-Fi)
npm run typecheck && npm run lint && npm test
npm run e2e          # Playwright, iPhone 15 viewport
```

## Content pipeline

Lessons live in `content/*.json` and must pass `pipeline/verify.py` (SymPy answer checks + KaTeX rendering) before they ship. The app only loads lessons marked `"verified": true`.

Windows (PowerShell):

```
py -3.12 -m venv pipeline\.venv
pipeline\.venv\Scripts\Activate.ps1
pip install -r pipeline\requirements.txt
python pipeline\verify.py
python pipeline\generate.py --skill two-step-equations   # needs ANTHROPIC_API_KEY
python pipeline\verify.py --drafts                      # promote passing drafts to content/
```

Unit 1 lessons are hand-written in `pipeline/lessons_src/unit1.py`.

The placement test pool (one item per skill) is written in `pipeline/placement_src.py`. Regenerate it with `python pipeline/placement_src.py`, then check it with `python pipeline/verify.py --problems`.

Review problems (four difficulty levels per skill) are generated from templates in `pipeline/pools_src.py` into `content/problems/review.json`: run `python pipeline/pools_src.py`, then `python pipeline/verify.py --problems`.

Pictures (number lines, sign trackers, boxed order-of-operations steps, fraction bars, percent bars) are never written by hand: `verify.py` derives each step's `visual` from its SymPy answer with `pipeline/visuals.py` and checks that the picture lands on the answer. Sanity checks: `python pipeline/test_visuals.py`.

## Deploy

Vercel builds every push (`vercel.json`). On the iPhone: open the site in Safari, then Share > Add to Home Screen.
