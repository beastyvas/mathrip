import { AnimatePresence, motion, useAnimate } from "framer-motion";
import type { MathfieldElement } from "mathlive";
import { useEffect, useMemo, useRef, useState } from "react";
import { Button } from "../components/Button";
import { loadMathLive, MathFieldContext } from "../components/MathInput";
import { MathKeypad } from "../components/MathKeypad";
import { ReportSheet, type ReportTarget } from "../components/ReportSheet";
import { ScratchPad, type Stroke } from "../components/ScratchPad";
import { FeedbackSheet, Hints } from "../components/StepChrome";
import { ContentStore } from "../content/store";
import type { Lesson } from "../content/types";
import { graders, isGradable, type GradeResult } from "../graders";
import { recordAttempt } from "../lib/progress";
import { sounds } from "../lib/sound";
import { keypadFor, StepView } from "../steps/StepView";

export interface StepOutcome {
  stepId: string;
  firstTryCorrect: boolean;
  solved: boolean;
  misses: number;
  hintsUsed: number;
  ms: number;
}

export interface LessonResult {
  skillId: string;
  title: string;
  outcomes: StepOutcome[];
  durationMs: number;
}

const MAX_MISSES = 2;

const KEEP_ON_RETRY = new Set(["orderSteps", "graphPlot", "sliderExplore", "numberLine", "matchPairs", "fillBlanks"]);

export function LessonPlayer({ skillId, onExit, onDone }: { skillId: string; onExit: () => void; onDone: (r: LessonResult) => void }) {
  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    ContentStore.lesson(skillId).then(setLesson, (e: Error) => setError(e.message));
  }, [skillId]);

  if (error) {
    return (
      <Shell progress={0} onExit={onExit}>
        <p className="p-6 text-ink-soft">This lesson couldn't load: {error}</p>
      </Shell>
    );
  }
  if (!lesson) return <Shell progress={0} onExit={onExit}>{null}</Shell>;
  return <Player lesson={lesson} onExit={onExit} onDone={onDone} />;
}

function Player({ lesson, onExit, onDone }: { lesson: Lesson; onExit: () => void; onDone: (r: LessonResult) => void }) {
  // ?step=<step id> opens a lesson at that step (used by tests and handy for checking content).
  const [index, setIndex] = useState(() => Math.max(0, lesson.steps.findIndex((s) => s.id === new URLSearchParams(location.search).get("step"))));
  const [value, setValue] = useState<unknown>(null);
  const [result, setResult] = useState<GradeResult | null>(null);
  const [misses, setMisses] = useState(0);
  /** The last wrong answer, so a smarter hint can talk about it after a pick is cleared. */
  const [lastMiss, setLastMiss] = useState<unknown>(null);
  const [hintsShown, setHintsShown] = useState(0);
  const [showWhy, setShowWhy] = useState(false);
  const outcomes = useRef<StepOutcome[]>([]);
  const startedAt = useRef(Date.now());
  const stepStartedAt = useRef(Date.now());
  const scroller = useRef<HTMLDivElement>(null);
  const mathField = useRef<MathfieldElement | null>(null);
  const [shakeScope, animate] = useAnimate<HTMLDivElement>();

  const step = lesson.steps[index]!;
  const keypad = keypadFor(step);
  const gradable = isGradable(step.type);
  const grader = graders[step.type];
  const canCheck = useMemo(() => (grader ? grader.canCheck(step, value as never) : false), [grader, step, value]);
  const failedOut = result !== null && !result.correct && misses >= MAX_MISSES;
  const finished = result?.correct || failedOut;

  function check() {
    if (!grader || !canCheck) return;
    const r = grader.grade(step, value as never);
    const nextMisses = r.correct ? misses : misses + 1;
    setResult(r);
    setMisses(nextMisses);
    if (!r.correct) setLastMiss(value);
    if (r.correct) sounds.correct();
    else {
      sounds.incorrect();
      if (shakeScope.current && !reducedMotion()) void animate(shakeScope.current, { x: [0, -9, 8, -5, 3, 0] }, { duration: 0.4, ease: "easeInOut" });
    }
    if (!r.correct && nextMisses >= MAX_MISSES) setShowWhy(true);
    void recordAttempt({
      skillId: lesson.skillId,
      stepId: step.id,
      source: "lesson",
      correct: r.correct,
      response: JSON.stringify(value),
      hintsUsed: hintsShown,
      attemptNumber: nextMisses + (r.correct ? 1 : 0),
    });
  }

  function retry() {
    setResult(null);
    // Typed answers, orderings and drawn/dragged answers stay so they can be fixed; picks are cleared.
    if (!keypad && !KEEP_ON_RETRY.has(step.type)) setValue(null);
  }

  function next() {
    if (gradable) {
      outcomes.current.push({
        stepId: step.id,
        firstTryCorrect: !!result?.correct && misses === 0,
        solved: !!result?.correct,
        misses,
        hintsUsed: hintsShown,
        ms: Date.now() - stepStartedAt.current,
      });
    }
    if (index + 1 >= lesson.steps.length) {
      sounds.complete();
      onDone({ skillId: lesson.skillId, title: lesson.title, outcomes: outcomes.current, durationMs: Date.now() - startedAt.current });
      return;
    }
    setIndex(index + 1);
    setValue(null);
    setResult(null);
    setMisses(0);
    setLastMiss(null);
    setHintsShown(0);
    setShowWhy(false);
    stepStartedAt.current = Date.now();
    scroller.current?.scrollTo({ top: 0 });
  }

  const progress = (index + (finished || !gradable ? 1 : 0)) / lesson.steps.length;

  return (
    <MathFieldContext.Provider value={mathField}>
    <Shell progress={progress} onExit={onExit} scratch={gradable ? { key: step.id, prompt: step.prompt } : undefined}
      report={{ stepId: step.id, skillId: lesson.skillId, where: "lesson", prompt: step.prompt }}
    >
      <div ref={scroller} className={`scroll-area flex-1 px-5 pt-4 ${keypad ? "pb-8" : "pb-56"}`}>
        <AnimatePresence mode="wait" initial={false}>
          <motion.div
            key={step.id}
            initial={{ opacity: 0, x: 24 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -24 }}
            transition={{ duration: 0.18, ease: "easeOut" }}
            className="mx-auto max-w-xl"
            data-testid="step"
            data-step-id={step.id}
          >
            <div ref={shakeScope}>
              <StepView step={step} value={value} onChange={setValue} result={result} />
            </div>

            {gradable && <Hints step={step} value={value ?? lastMiss} shown={hintsShown} onMore={() => setHintsShown((n) => n + 1)} locked={finished} />}
          </motion.div>
        </AnimatePresence>
      </div>

      <footer className="safe-bottom relative z-10">
        <FeedbackSheet
          result={result}
          title={result?.correct ? "Correct" : failedOut ? "Let's look at it" : "Not quite"}
          explanation={step.explanation}
          visual={step.visual}
          showWhy={showWhy}
          onWhy={() => setShowWhy(true)}
        />
        <div className="pointer-events-none relative mx-auto max-w-xl px-4 pb-4 pt-3 [&>*]:pointer-events-auto">
          {keypad && (
            <div className={`mb-3 ${result ? "invisible" : ""}`} aria-hidden={!!result}>
              <MathKeypad kind={keypad} disabled={!!result} />
            </div>
          )}
          {!gradable ? (
            <Button testId="primary" onClick={next}>Continue</Button>
          ) : !result ? (
            <Button testId="primary" onClick={check} disabled={!canCheck}>Check</Button>
          ) : finished ? (
            <Button testId="primary" variant={result.correct ? "good" : "miss"} onClick={next}>Continue</Button>
          ) : (
            <Button testId="primary" variant="miss" onClick={retry}>Try again</Button>
          )}
        </div>
      </footer>
    </Shell>
    </MathFieldContext.Provider>
  );
}

export function reducedMotion(): boolean {
  return typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
}

export function Shell({
  progress,
  onExit,
  scratch,
  report,
  children,
}: {
  progress: number;
  onExit: () => void;
  /** The current problem; shows the scratch-pad button. Ink is kept per problem key. */
  scratch?: { key: string; prompt: string };
  /** The current step; shows the "Report a problem" flag. */
  report?: ReportTarget;
  children: React.ReactNode;
}) {
  const [open, setOpen] = useState(false);
  const [reporting, setReporting] = useState(false);
  // Start fetching MathLive as soon as any problem screen shows, without blocking its paint.
  useEffect(() => {
    void loadMathLive();
  }, []);
  const [reported, setReported] = useState<string | null>(null);
  const [ink, setInk] = useState<{ key: string; strokes: Stroke[] }>({ key: "", strokes: [] });
  const strokes = scratch && ink.key === scratch.key ? ink.strokes : [];
  const used = strokes.length > 0;
  return (
    <div className="graph-paper relative flex h-dvh flex-col">
      <header className="safe-top no-select z-10 bg-paper/90 backdrop-blur">
        <div className="mx-auto flex max-w-xl items-center gap-3 px-3 py-2">
          <button
            type="button"
            aria-label="Close lesson"
            data-testid="close-lesson"
            onClick={onExit}
            className="grid h-11 w-11 place-items-center rounded-full text-ink-soft"
          >
            <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
              <path d="M4 4l12 12M16 4L4 16" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" />
            </svg>
          </button>
          <div className="h-3 flex-1 overflow-hidden rounded-full bg-grid" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(progress * 100)}>
            <motion.div className="h-full rounded-full bg-accent" animate={{ width: `${progress * 100}%` }} transition={{ type: "spring", stiffness: 200, damping: 30 }} />
          </div>
          {report && (
            <button
              type="button"
              aria-label="Report a problem"
              data-testid="open-report"
              onClick={() => setReporting(true)}
              className={`grid h-11 w-11 place-items-center rounded-full ${reported === report.stepId ? "text-accent" : "text-ink-soft"}`}
            >
              <svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M5 21V4m0 0h11l-2 4 2 4H5"
                  fill={reported === report.stepId ? "currentColor" : "none"}
                  stroke="currentColor"
                  strokeWidth="1.9"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </button>
          )}
          {scratch ? (
            <button
              type="button"
              aria-label="Scratch pad"
              data-testid="open-scratch"
              onClick={() => setOpen(true)}
              className={`relative grid h-11 w-11 place-items-center rounded-full ${used ? "bg-accent/12 text-accent" : "text-ink-soft"}`}
            >
              <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M4 20l1-4L16.5 4.5a2.1 2.1 0 013 3L8 19zM14.5 6.5l3 3"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.9"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </button>
          ) : (
            <div className="w-11" />
          )}
        </div>
      </header>
      {children}
      <AnimatePresence>
        {open && scratch && (
          <ScratchPad
            key="scratch"
            prompt={scratch.prompt}
            strokes={strokes}
            onChange={(next) => setInk({ key: scratch.key, strokes: next })}
            onClose={() => setOpen(false)}
          />
        )}
        {reporting && report && (
          <ReportSheet
            key="report"
            target={report}
            onClose={(saved) => {
              setReporting(false);
              if (saved) setReported(report.stepId);
            }}
          />
        )}
      </AnimatePresence>
    </div>
  );
}
