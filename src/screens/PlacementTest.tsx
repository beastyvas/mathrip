import { AnimatePresence, motion } from "framer-motion";
import type { MathfieldElement } from "mathlive";
import { useEffect, useMemo, useRef, useState } from "react";
import { Button } from "../components/Button";
import { Logo } from "../components/Logo";
import { MathFieldContext } from "../components/MathInput";
import { MathKeypad } from "../components/MathKeypad";
import { ContentStore } from "../content/store";
import type { Problem } from "../content/types";
import { graders } from "../graders";
import { applyAnswer, initPlacement, nextSkill, placementResult, settled, type PlacementState } from "../lib/placement";
import { savePlacement } from "../lib/progress";
import { sounds } from "../lib/sound";
import { keypadFor, StepView } from "../steps/StepView";
import { Shell } from "./LessonPlayer";

/** The test covers what has a lesson; planned skills would only pad the count. */
const testedSkills = () => ContentStore.orderedSkills().filter((s) => ContentStore.hasLesson(s.id));

type Phase = "intro" | "run" | "results";

/**
 * Adaptive placement: one question per skill, chosen to split the remaining skills in half
 * along the prerequisite graph. No hints and no per-question feedback; "I don't know" is
 * always fine and makes the result more accurate than a guess.
 */
export function PlacementTest({ onExit, onDone }: { onExit: () => void; onDone: () => void }) {
  const ordered = useMemo(() => testedSkills(), []);
  const [items, setItems] = useState<Map<string, Problem> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [phase, setPhase] = useState<Phase>("intro");
  const [state, setState] = useState<PlacementState>(() => initPlacement(ordered));
  const [value, setValue] = useState<unknown>(null);
  const mathField = useRef<MathfieldElement | null>(null);

  useEffect(() => {
    ContentStore.placement().then(
      (ps) => setItems(new Map(ps.map((p) => [p.skillId, p]))),
      (e: Error) => setError(e.message),
    );
  }, []);

  const currentSkill = items ? nextSkill(state, ordered, (id) => items.has(id)) : null;
  const item = currentSkill ? items?.get(currentSkill) : undefined;

  function answer(skipped: boolean) {
    if (!item) return;
    const grader = graders[item.step.type];
    const correct = !skipped && !!grader && grader.canCheck(item.step, value as never) && grader.grade(item.step, value as never).correct;
    sounds.tap();
    const next = applyAnswer(state, ordered, { skillId: item.skillId, itemId: item.id, correct, skipped });
    setState(next);
    setValue(null);
    if (!nextSkill(next, ordered, (id) => items!.has(id))) finish(next);
  }

  function finish(final: PlacementState) {
    const r = placementResult(final, ordered);
    void savePlacement({ known: r.known, unknown: r.unknown, answers: final.answers }, (itemId) =>
      [...(items?.values() ?? [])].find((p) => p.id === itemId)?.difficulty,
    );
    sounds.complete();
    setPhase("results");
  }

  if (error) {
    return (
      <Shell progress={0} onExit={onExit}>
        <p className="p-6 text-ink-soft">The placement test couldn't load: {error}</p>
      </Shell>
    );
  }

  if (phase === "intro") return <Intro ready={!!items} onStart={() => setPhase("run")} onExit={onExit} />;
  if (phase === "results") return <Results state={state} onDone={onDone} />;
  if (!item) return <Shell progress={settled(state)} onExit={onExit}>{null}</Shell>;

  const step = item.step;
  const keypad = keypadFor(step);
  const grader = graders[step.type];
  const canSubmit = !!grader && grader.canCheck(step, value as never);

  return (
    <MathFieldContext.Provider value={mathField}>
      <Shell progress={settled(state)} onExit={onExit} scratch={{ key: item.id, prompt: step.prompt }}
        report={{ stepId: item.id, skillId: item.skillId, where: "placement", prompt: step.prompt }}
      >
        <div className={`scroll-area flex-1 px-5 pt-4 ${keypad ? "pb-8" : "pb-40"}`}>
          <AnimatePresence mode="wait" initial={false}>
            <motion.div
              key={item.id}
              initial={{ opacity: 0, x: 24 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -24 }}
              transition={{ duration: 0.18, ease: "easeOut" }}
              className="mx-auto max-w-xl"
              data-testid="placement-item"
              data-skill={item.skillId}
            >
              <p className="mb-3 font-round text-[14px] font-semibold text-ink-soft">Question {state.answers.length + 1}</p>
              <StepView step={step} value={value} onChange={setValue} result={null} />
            </motion.div>
          </AnimatePresence>
        </div>
        <footer className="safe-bottom relative z-10">
          <div className="relative mx-auto max-w-xl px-4 pt-3 pb-4">
            {keypad && (
              <div className="mb-3">
                <MathKeypad kind={keypad} disabled={false} />
              </div>
            )}
            <div className="flex gap-3">
              <Button variant="quiet" testId="placement-skip" onClick={() => answer(true)} className="flex-1">
                I don't know
              </Button>
              <Button testId="placement-submit" onClick={() => answer(false)} disabled={!canSubmit} className="flex-1">
                Submit
              </Button>
            </div>
          </div>
        </footer>
      </Shell>
    </MathFieldContext.Provider>
  );
}

function Intro({ ready, onStart, onExit }: { ready: boolean; onStart: () => void; onExit: () => void }) {
  return (
    <div className="graph-paper safe-top safe-bottom flex h-dvh flex-col px-6" data-testid="placement-intro">
      <div className="mx-auto flex w-full max-w-xl flex-1 flex-col justify-center">
        <Logo size={56} />
        <h1 className="mt-6 font-round text-[30px] font-bold leading-tight">Find your level</h1>
        <p className="mt-3 text-[17px] leading-relaxed text-ink-soft">
          About 5 to 24 questions, from integers up to quadratics. Each answer tells the test which skills to check next, so
          questions jump around in difficulty.
        </p>
        <ul className="mt-5 space-y-2 text-[16px]">
          <li>• No hints and no score per question.</li>
          <li>• Tap <b>I don't know</b> instead of guessing. It makes the result more accurate.</li>
          <li>• Skills you already know get marked, so you can skip ahead. Every lesson stays open.</li>
        </ul>
      </div>
      <div className="mx-auto w-full max-w-xl space-y-3 pb-4">
        <Button testId="placement-start" onClick={onStart} disabled={!ready}>
          Start
        </Button>
        <Button variant="quiet" onClick={onExit}>
          Not now
        </Button>
      </div>
    </div>
  );
}

function Results({ state, onDone }: { state: PlacementState; onDone: () => void }) {
  const ordered = testedSkills();
  const r = placementResult(state, ordered);
  const known = new Set(r.known);
  const start = r.startAt ? ContentStore.skill(r.startAt) : undefined;
  const solved = state.answers.filter((a) => a.correct).length;

  return (
    <div className="graph-paper safe-top safe-bottom flex h-dvh flex-col" data-testid="placement-results">
      <div className="scroll-area flex-1 px-6 pt-8 pb-6">
        <div className="mx-auto max-w-xl">
          <p className="font-round text-[15px] font-semibold text-ink-soft">Placement result</p>
          <h1 className="mt-1 font-round text-[30px] font-bold leading-tight">
            You know <span className="text-good">{r.known.length}</span> of {ordered.length} skills
          </h1>
          <p className="mt-2 text-[16px] text-ink-soft">
            {solved} of {state.answers.length} questions right. Skills you showed, and the ones they build on, are marked as known.
          </p>

          {start && (
            <div className="mt-6 rounded-3xl bg-accent p-5 text-accent-ink" data-testid="placement-start-at">
              <p className="text-[15px] opacity-80">Start here</p>
              <p className="mt-1 font-round text-[22px] font-bold leading-tight">{start.name}</p>
              {!ContentStore.hasLesson(start.id) && <p className="mt-2 text-[15px] opacity-80">This lesson is still being written.</p>}
            </div>
          )}

          <ul className="mt-6 space-y-3">
            {ContentStore.course.units.filter((u) => u.skills.some((id) => ContentStore.hasLesson(id))).map((u, i) => {
              const k = u.skills.filter((id) => known.has(id)).length;
              return (
                <motion.li
                  key={u.id}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.1 + i * 0.07 }}
                  className="rounded-2xl bg-sheet p-4 ring-1 ring-grid"
                >
                  <div className="flex items-baseline justify-between">
                    <span className="font-round text-[17px] font-semibold">{u.title}</span>
                    <span className="font-round text-[15px] font-bold tabular-nums text-ink-soft">
                      {k}/{u.skills.length}
                    </span>
                  </div>
                  <div className="mt-2 h-2 overflow-hidden rounded-full bg-grid">
                    <motion.div
                      className="h-full rounded-full bg-good"
                      initial={{ width: 0 }}
                      animate={{ width: `${(k / u.skills.length) * 100}%` }}
                      transition={{ delay: 0.25 + i * 0.07, duration: 0.6, ease: "easeOut" }}
                    />
                  </div>
                </motion.li>
              );
            })}
          </ul>
        </div>
      </div>
      <div className="mx-auto w-full max-w-xl px-6 pb-4">
        <Button testId="placement-done" onClick={onDone}>
          Start learning
        </Button>
      </div>
    </div>
  );
}
