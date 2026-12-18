# CLAUDE.md — standing instructions

Project: "Axiom" — a personal, offline-first math learning web app (installable PWA, used mainly as an iPhone home-screen app) teaching pre-algebra through calculus with short, problem-first interactive lessons, instant feedback, hints, and FSRS spaced review. Personal use. Dev machines: Windows (PowerShell) locally and Claude Code cloud sessions (Linux); scripts must run on both. Deploy target is Vercel (deploys on every push).

Stack: Vite + React + TypeScript (strict) + Tailwind, vite-plugin-pwa, KaTeX, MathLive, @cortex-js/compute-engine, Mafs, ts-fsrs, Dexie, Framer Motion, zod (content validation). Testing: Vitest + Playwright (iPhone 15 viewport). No other dependencies without asking me.

Hard rules:
- All lesson content is ORIGINAL or adapted from openly licensed sources (OpenStax CC BY-NC-SA, APEX CC BY-NC, Active Calculus, GSM8K MIT, DeepMind mathematics_dataset Apache-2.0). Never copy or imitate Brilliant.org content, names, characters, art or branding. Every lesson carries a source {title, url, license, adapted}.
- Content lives in /content/*.json, validated against /schema/lesson.schema.json, bundled with the app and precached for offline use. The app never asks an LLM for a graded answer at runtime.
- Every gradable answer must be verified by the Python SymPy pipeline in /pipeline (verified: true) before it ships.
- Each interaction type = one React component + one pure TypeScript grader implementing StepGrader, with unit tests.
- Mobile-first: design for a 390px-wide iPhone in standalone mode. Respect safe-area insets (env(safe-area-inset-*)), use 100dvh, tap targets of at least 44px, no hover-only UI, no layout shift when the MathLive keyboard opens. Light and dark mode.
- Feel: fast and calm. Instant feedback animations (Framer Motion), subtle sounds with a mute toggle, no clutter. The app should feel native, never like a website.
- User data stays in IndexedDB (Dexie). Call navigator.storage.persist() on first launch. Always keep export/import of progress JSON working.
- After each task: run typecheck, lint and tests, then summarize what changed and how to test it on my phone.

Commands:
- App: `npm install`, `npm run dev`, `npm run typecheck`, `npm run lint`, `npm test`, `npm run e2e`, `npm run build`
- Pipeline (from repo root): create venv in `pipeline/.venv`, `pip install -r pipeline/requirements.txt`, then `python pipeline/verify.py` (no API key needed) or `python pipeline/generate.py --skill <id>` (needs ANTHROPIC_API_KEY).
