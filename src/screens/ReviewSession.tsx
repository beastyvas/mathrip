import { AnimatePresence, motion, useAnimate } from "framer-motion";
import type { MathfieldElement } from "mathlive";
import { useEffect, useMemo, useRef, useState } from "react";
import { Button } from "../components/Button";
import { MathFieldContext } from "../components/MathInput";
import { MathKeypad } from "../components/MathKeypad";
import { FeedbackSheet, Hints } from "../components/StepChrome";
import { ContentStore } from "../content/store";
import type { Problem } from "../content/types";
import { db, type SkillState } from "../db/db";
import { graders, type GradeResult } from "../graders";
import { dueStates, finishReviewSession, recordAttempt, saveUnitReview, type ReviewAnswer } from "../lib/progress";
import { buildSession, buildUnitReview, insertRemediation, PASS_MARK, pickProblems, remediationTarget, rng } from "../lib/review";
import { Rating, retrievability, type Grade } from "../lib/srs";
import { sounds } from "../lib/sound";
import { keypadFor, StepView } from "../steps/StepView";
import { reducedMotion, Shell } from "./LessonPlayer";

export type ReviewMode = { kind: "review" } | { kind: "unit"; unitId: string };

const WEEK = 7 * 86_400_000;

interface Plan {
  queue: Problem[];
  pool: Problem[];
  states: Map<string, SkillState>;
}

async function plan(mode: ReviewMode): Promise<Plan> {
  const pool = await ContentStore.reviewPool();
  const states = new Map((await db.skillStates.toArray()).map((s) => [s.skillId, s]));
  const seed = Date.now() % 2 ** 31;
  if (mode.kind === "unit") {
    const unit = ContentStore.course.units.find((u) => u.id === mode.unitId);
    const queue = buildUnitReview(unit?.skills ?? [], pool, (id) => states.get(id)?.difficulty ?? 3, rng(seed));
    return { queue, pool, states };
  }
  const since = Date.now() - WEEK;
  const recent = new Set((await db.attempts.where("at").above(since).toArray()).filter((a) => a.source === "review").map((a) => a.stepId));
  const due = await dueStates();
  return { queue: buildSession(due.slice(0, 15), pool, rng(seed), recent), pool, states };
}

export function ReviewSession({ mode, onExit }: { mode: ReviewMode; onExit: () => void }) {
  const [p, setP] = useState<Plan | null>(null);
  useEffect(() => {
    void plan(mode).then(setP);
  }, [mode]);
  if (!p) return <Shell progress={0} onExit={onExit}>{null}</Shell>;
  if (p.queue.length === 0) {
    return (
      <Shell progress={0} onExit={onExit}>
        <div className="mx-auto flex max-w-xl flex-1 flex-col justify-center px-6 text-center">
          <p className="font-round text-[22px] font-bold">Nothing to review right now</p>
          <p className="mt-2 text-ink-soft">Skills come back here right before you'd forget them.</p>
          <div className="mt-6">
            <Button onClick={onExit}>Done</Button>
          </div>
        </div>
      </Shell>
    );
  }
  return <Session mode={mode} plan={p} onExit={onExit} />;
}

interface Summary {
  answers: ReviewAnswer[];
  ratings: Map<string, Grade>;
  states: Map<string, SkillState>;
}

function Session({ mode, plan: initial, onExit }: { mode: ReviewMode; plan: Plan; onExit: () => void }) {
  const [queue, setQueue] = useState(initial.queue);
  const [index, setIndex] = useState(0);
  const [value, setValue] = useState<unknown>(null);
  const [result, setResult] = useState<GradeResult | null>(null);
  const [hintsShown, setHintsShown] = useState(0);
  const [showWhy, setShowWhy] = useState(false);
  const [note, setNote] = useState<string | undefined>();
  const [summary, setSummary] = useState<Summary | null>(null);
  const answers = useRef<ReviewAnswer[]>([]);
  const misses = useRef(new Map<string, number>());
  const remediated = useRef(new Set<string>());
  const stepStartedAt = useRef(Date.now());
  const rand = useMemo(() => rng(Date.now() % 2 ** 31), []);
  const scroller = useRef<HTMLDivElement>(null);
  const mathField = useRef<MathfieldElement | null>(null);
  const [shakeScope, animate] = useAnimate<HTMLDivElement>();

  const problem = queue[index]!;
  const step = problem.step;
  const keypad = keypadFor(step);
  const grader = graders[step.type];
  const canCheck = useMemo(() => (grader ? grader.canCheck(step, value as never) : false), [grader, step, value]);

  function check() {
    if (!grader || !canCheck) return;
    const r = grader.grade(step, value as never);
    setResult(r);
    if (r.correct) sounds.correct();
    else {
      sounds.incorrect();
      setShowWhy(true);
      if (shakeScope.current && !reducedMotion()) void animate(shakeScope.current, { x: [0, -9, 8, -5, 3, 0] }, { duration: 0.4, ease: "easeInOut" });
    }
    answers.current.push({
      skillId: problem.skillId,
      problemId: problem.id,
      difficulty: problem.difficulty,
      correct: r.correct,
      hintsUsed: hintsShown,
      ms: Date.now() - stepStartedAt.current,
    });
    void recordAttempt({
      skillId: problem.skillId,
      stepId: problem.id,
      source: "review",
      correct: r.correct,
      response: JSON.stringify(value),
      hintsUsed: hintsShown,
      attemptNumber: 1,
      difficulty: problem.difficulty,
    });
    if (!r.correct && mode.kind === "review") remediate();
  }

  /** Two misses on a skill: add 3 problems on its shakiest prerequisite (once per skill). */
  function remediate() {
    const m = (misses.current.get(problem.skillId) ?? 0) + 1;
    misses.current.set(problem.skillId, m);
    if (m < 2 || remediated.current.has(problem.skillId)) return;
    remediated.current.add(problem.skillId);
    const skill = ContentStore.skill(problem.skillId);
    if (!skill) return;
    const now = new Date();
    const target = remediationTarget(skill, (id) => ContentStore.hasReview(id), (id) => retrievability(initial.states.get(id)?.card, now));
    if (!target) return;
    const seen = new Set(queue.map((q) => q.id));
    const extra = pickProblems(initial.pool, target, initial.states.get(target)?.difficulty ?? 1, 3, rand, seen);
    if (extra.length === 0) return;
    setQueue(insertRemediation(queue, index, extra));
    setNote(`Adding ${extra.length} warm-up problems on ${ContentStore.skill(target)?.name ?? target}.`);
  }

  async function next() {
    if (index + 1 >= queue.length) {
      sounds.complete();
      const list = answers.current;
      let ratings = new Map<string, Grade>();
      if (mode.kind === "unit") {
        const score = list.filter((a) => a.correct).length / list.length;
        await saveUnitReview(mode.unitId, score, [...new Set(list.map((a) => a.skillId))]);
      } else {
        ratings = await finishReviewSession(list);
      }
      const states = new Map((await db.skillStates.toArray()).map((s) => [s.skillId, s]));
      setSummary({ answers: list, ratings, states });
      return;
    }
    setIndex(index + 1);
    setValue(null);
    setResult(null);
    setHintsShown(0);
    setShowWhy(false);
    setNote(undefined);
    stepStartedAt.current = Date.now();
    scroller.current?.scrollTo({ top: 0 });
  }

  if (summary) return <ReviewDone mode={mode} summary={summary} onDone={onExit} />;

  const progress = (index + (result ? 1 : 0)) / queue.length;
  const skillName = ContentStore.skill(problem.skillId)?.name ?? "";

  return (
    <MathFieldContext.Provider value={mathField}>
      <Shell progress={progress} onExit={onExit} scratch={{ key: `${problem.id}-${index}`, prompt: step.prompt }}
        report={{ stepId: problem.id, skillId: problem.skillId, where: "review", prompt: step.prompt }}
      >
        <div ref={scroller} className={`scroll-area flex-1 px-5 pt-4 ${keypad ? "pb-8" : "pb-56"}`}>
          <AnimatePresence mode="wait" initial={false}>
            <motion.div
              key={`${problem.id}-${index}`}
              initial={{ opacity: 0, x: 24 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -24 }}
              transition={{ duration: 0.18, ease: "easeOut" }}
              className="mx-auto max-w-xl"
              data-testid="review-item"
              data-skill={problem.skillId}
              data-problem={problem.id}
            >
              <p className="mb-3 text-[14px] font-semibold uppercase tracking-wide text-ink-soft">{skillName}</p>
              <div ref={shakeScope}>
                <StepView step={step} value={value} onChange={setValue} result={result} />
              </div>
              <Hints step={step} value={value} shown={hintsShown} onMore={() => setHintsShown((n) => n + 1)} locked={!!result} />
            </motion.div>
          </AnimatePresence>
        </div>

        <footer className="safe-bottom relative z-10">
          <FeedbackSheet
            result={result}
            title={result?.correct ? "Correct" : "Let's look at it"}
            explanation={step.explanation}
            visual={step.visual}
            showWhy={showWhy}
            onWhy={() => setShowWhy(true)}
            note={note}
          />
          <div className="pointer-events-none relative mx-auto max-w-xl px-4 pb-4 pt-3 [&>*]:pointer-events-auto">
            {keypad && (
              <div className={`mb-3 ${result ? "invisible" : ""}`} aria-hidden={!!result}>
                <MathKeypad kind={keypad} disabled={!!result} />
              </div>
            )}
            {!result ? (
              <Button testId="primary" onClick={check} disabled={!canCheck}>
                Check
              </Button>
            ) : (
              <Button testId="primary" variant={result.correct ? "good" : "miss"} onClick={() => void next()}>
                Continue
              </Button>
            )}
          </div>
        </footer>
      </Shell>
    </MathFieldContext.Provider>
  );
}

function whenNext(due: number | undefined): string {
  if (!due) return "";
  const days = Math.max(1, Math.round((due - Date.now()) / 86_400_000));
  return days === 1 ? "tomorrow" : `in ${days} days`;
}

const RATING_COPY: Record<number, string> = {
  [Rating.Again]: "Shaky",
  [Rating.Hard]: "Getting there",
  [Rating.Good]: "Solid",
  [Rating.Easy]: "Locked in",
};

function ReviewDone({ mode, summary, onDone }: { mode: ReviewMode; summary: Summary; onDone: () => void }) {
  const { answers } = summary;
  const right = answers.filter((a) => a.correct).length;
  const score = answers.length ? right / answers.length : 1;
  const skills = [...new Set(answers.map((a) => a.skillId))];
  const unit = mode.kind === "unit" ? ContentStore.course.units.find((u) => u.id === mode.unitId) : undefined;
  const passed = score >= PASS_MARK;

  return (
    <div className="graph-paper safe-top safe-bottom flex h-dvh flex-col px-6" data-testid="review-complete">
      <div className="mx-auto flex w-full max-w-xl flex-1 flex-col justify-center">
        <h1 className="text-center font-round text-[28px] font-bold leading-tight">
          {mode.kind === "unit" ? (passed ? "Unit review passed" : "Unit review done") : "Review done"}
        </h1>
        <p className="mt-2 text-center text-[17px] text-ink-soft" data-testid="review-score">
          {right} of {answers.length} right
          {mode.kind === "unit" && unit
            ? passed
              ? `. The unit after ${unit.title} is open.`
              : `. ${Math.round(PASS_MARK * 100)}% opens the next unit; try again any time.`
            : ""}
        </p>

        {mode.kind === "review" && (
          <ul className="mt-8 space-y-2">
            {skills.map((id, i) => {
              const rating = summary.ratings.get(id);
              return (
                <motion.li
                  key={id}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.1 + i * 0.06 }}
                  className="flex items-center justify-between gap-3 rounded-2xl bg-sheet px-4 py-3 ring-1 ring-grid"
                  data-testid="review-skill"
                >
                  <span>
                    <span className="block font-round text-[16px] font-semibold">{ContentStore.skill(id)?.name ?? id}</span>
                    <span className="text-[14px] text-ink-soft">Next review {whenNext(summary.states.get(id)?.due)}</span>
                  </span>
                  <span className={`shrink-0 text-[14px] font-semibold ${rating === Rating.Again ? "text-miss" : "text-good"}`}>
                    {rating ? RATING_COPY[rating] : ""}
                  </span>
                </motion.li>
              );
            })}
          </ul>
        )}
      </div>
      <div className="mx-auto w-full max-w-xl pb-4">
        <Button testId="review-finish" onClick={onDone}>
          Done
        </Button>
      </div>
    </div>
  );
}
