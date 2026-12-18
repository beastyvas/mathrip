import { motion } from "framer-motion";
import { Button } from "../components/Button";
import type { LessonResult } from "./LessonPlayer";

export function summarize(r: LessonResult) {
  const total = r.outcomes.length;
  const firstTry = r.outcomes.filter((o) => o.firstTryCorrect).length;
  return { total, firstTry, accuracy: total ? firstTry / total : 1 };
}

function formatTime(ms: number): string {
  const s = Math.max(1, Math.round(ms / 1000));
  return s < 60 ? `${s}s` : `${Math.floor(s / 60)}m ${String(s % 60).padStart(2, "0")}s`;
}

export function LessonComplete({ result, onDone }: { result: LessonResult; onDone: () => void }) {
  const { total, firstTry, accuracy } = summarize(result);
  const pct = Math.round(accuracy * 100);
  return (
    <div className="graph-paper safe-top safe-bottom flex h-dvh flex-col px-6" data-testid="lesson-complete">
      <div className="mx-auto flex w-full max-w-xl flex-1 flex-col justify-center">
        <motion.svg
          viewBox="0 0 120 120"
          className="mx-auto mb-8 h-32 w-32"
          initial="hidden"
          animate="shown"
          aria-hidden="true"
        >
          <circle cx="60" cy="60" r="52" fill="none" stroke="var(--color-grid)" strokeWidth="10" />
          <motion.circle
            cx="60"
            cy="60"
            r="52"
            fill="none"
            stroke="var(--color-good)"
            strokeWidth="10"
            strokeLinecap="round"
            transform="rotate(-90 60 60)"
            variants={{ hidden: { pathLength: 0 }, shown: { pathLength: accuracy } }}
            transition={{ duration: 0.9, ease: "easeOut" }}
          />
          <text x="60" y="68" textAnchor="middle" className="fill-ink font-round text-[26px] font-bold">
            {pct}%
          </text>
        </motion.svg>
        <h1 className="text-center font-round text-[28px] font-bold leading-tight">Lesson complete</h1>
        <p className="mt-2 text-center text-[17px] text-ink-soft">{result.title}</p>
        <dl className="mt-8 grid grid-cols-2 gap-3 text-center">
          <div className="rounded-2xl bg-sheet p-4 ring-1 ring-grid">
            <dt className="text-[14px] text-ink-soft">Right first try</dt>
            <dd className="mt-1 font-round text-[24px] font-bold tabular-nums">
              {firstTry}/{total}
            </dd>
          </div>
          <div className="rounded-2xl bg-sheet p-4 ring-1 ring-grid">
            <dt className="text-[14px] text-ink-soft">Time</dt>
            <dd className="mt-1 font-round text-[24px] font-bold tabular-nums">{formatTime(result.durationMs)}</dd>
          </div>
        </dl>
      </div>
      <div className="mx-auto w-full max-w-xl pb-4">
        <Button testId="finish" onClick={onDone}>Done</Button>
      </div>
    </div>
  );
}
