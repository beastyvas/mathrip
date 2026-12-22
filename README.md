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

Lessons are hand-written in `pipeline/lessons_src/unit1.py` … `unit6.py` (run one, then `verify.py --drafts`).

The placement test pool (one item per skill) is written in `pipeline/placement_src.py`. Regenerate it with `python pipeline/placement_src.py`, then check it with `python pipeline/verify.py --problems`.

Review problems (four difficulty levels, four problems each, for every skill) are generated from templates in `pipeline/pools_src.py` (unit 1) and `pipeline/pools_more.py` (units 2–6), `pipeline/pools_a2.py` and `pipeline/pools_fq.py` (Algebra 2) into `content/problems/review.json`: run `python pipeline/pools_src.py`, then `python pipeline/verify.py --problems`.

Pictures (number lines, sign trackers, boxed order-of-operations steps, fraction bars, percent bars) are never written by hand: `verify.py` derives each step's `visual` from its SymPy answer with `pipeline/visuals.py` and checks that the picture lands on the answer. Equations and expression rewrites get an `algebraSteps` picture (one move per line, from `pipeline/algebra_steps.py`), and the pipeline checks that every line still solves to the answer. Line and coordinate skills get a `graph` scene (`pipeline/graphs.py`: lines and points read from the prompt, plus a slope triangle, intercept or crossing point) whose claim is recomputed from the scene's own numbers and compared with the verified answer. Function and quadratic questions ask for a curve with `plot=` (`pipeline/curves.py`), and their worked steps come from `pipeline/quad_steps.py`. The app draws graphs with Mafs in a lazily loaded chunk. Sanity checks: `python pipeline/test_visuals.py`.

Interactive steps (`graphPlot` place points / drag a line, `sliderExplore`, `numberLine`, `matchPairs`, `fillBlanks`) keep their setup as JSON in `widget.params` (shapes in `src/content/widgets.ts`, spec for the generator in `WIDGET_SPECS` in `pipeline/common.py`). `pipeline/widgets.py` re-derives every answer with SymPy: points and lines from `answer.sympy`, slider values by solving for the targets (they must pin one answer), number-line sets with `solveset`, matched pairs by equivalence, and filled blanks by checking the identity and that no other tile choice also works. Write them with `Lesson.plot_points / plot_line / slider / number_line / match / blanks` in `pipeline/authoring.py`. Sanity checks: `python pipeline/test_widgets.py`. To open a lesson at one step (handy for checking content), add `?step=<step id>` to the URL before opening the lesson.

Problem reports: the flag on every step saves `{stepId, skillId, where, prompt, note, at}` on the phone. Profile → Export reports gives `axiom-reports-YYYY-MM-DD.json`; the `stepId` matches the step `id` in `content/*.json` (or the problem `id` in `content/problems/*.json` for review and placement), so find it in the matching `pipeline/lessons_src` file, fix it, and re-verify.

## Smarter hints (`/api/hint`)

When a step's built-in hints run out, "Ask for a smarter hint" sends the step and your answer to a Vercel function (`api/hint.ts`, logic in `server/hint.ts`), which asks Claude for one Socratic hint. It never grades anything, and hints are cached on the phone by step and answer.

Set these in Vercel (Project > Settings > Environment Variables), then redeploy:

- `ANTHROPIC_API_KEY`: a key from the Anthropic Console. Set a monthly spend limit there too; that is the hard stop.
- `HINT_PASSCODE`: any passcode you make up. Enter the same one in the app under Profile > Smarter hints.
- `HINT_MONTHLY_CAP_USD` (optional, default 1): the phone totals each month's cost and stops asking at this amount. The function counts too, but its counter and rate limits (8 a minute, 150 a day) reset when Vercel restarts it.

`npm run dev` doesn't serve the function, so hints say they're unavailable locally.

## Deploy

Vercel builds every push (`vercel.json`). On the iPhone: open the site in Safari, then Share > Add to Home Screen.
