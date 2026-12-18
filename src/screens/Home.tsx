import { motion } from "framer-motion";
import { Logo } from "../components/Logo";
import { currentStreak, reviewsDue } from "../lib/progress";
import { useLive } from "../lib/useLive";
import { useCourseProgress } from "../lib/useProgress";
import { db } from "../db/db";
import { localDay } from "../lib/dates";

export function Home({
  onOpenLesson,
  onOpenReview,
  onOpenLearn,
  onOpenPlacement,
}: {
  onOpenLesson: (id: string) => void;
  onOpenReview: () => void;
  onOpenLearn: () => void;
  onOpenPlacement: () => void;
}) {
  const { next, done, ordered, placed, placement } = useCourseProgress();
  const firstGap = ordered.find((s) => !done.has(s.id) && !placed.has(s.id));
  const streak = useLive(currentStreak, [], 0);
  const due = useLive(() => reviewsDue(), [], 0);
  const today = useLive(async () => (await db.dailyActivity.get(localDay())) ?? null, [], null);
  const shipped = ordered.filter((s) => s.hasLesson).length;

  return (
    <div className="scroll-area h-full px-5 pb-8">
      <header className="flex items-center justify-between pt-4">
        <div className="flex items-center gap-2.5">
          <Logo size={34} />
          <span className="font-round text-[22px] font-bold">Axiom</span>
        </div>
        <div className="flex items-center gap-1.5 rounded-full bg-sheet px-3.5 py-2 ring-1 ring-grid" data-testid="streak" aria-label={`${streak} day streak`}>
          <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">
            <path
              d="M12 2c1 3.5 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3.5 2-4.5 0 2 1 3 2 3 0-3-1-6 1-9.5z"
              fill={streak > 0 ? "var(--color-miss)" : "var(--color-grid)"}
            />
          </svg>
          <span className="font-round text-[17px] font-bold tabular-nums">{streak}</span>
        </div>
      </header>

      {next ? (
        <motion.button
          type="button"
          data-testid="continue-lesson"
          whileTap={{ scale: 0.98 }}
          onClick={() => onOpenLesson(next.id)}
          className="mt-8 block w-full rounded-3xl bg-accent p-6 text-left text-accent-ink"
        >
          <span className="text-[15px] opacity-80">{done.size === 0 && placed.size === 0 ? "Start here" : "Up next"}</span>
          <span className="mt-1 block font-round text-[26px] font-bold leading-tight">{next.name}</span>
          <span className="mt-6 inline-flex min-h-[44px] items-center rounded-full bg-accent-ink/15 px-5 font-round text-[17px] font-semibold">
            {done.size === 0 ? "Start lesson" : "Continue"}
          </span>
        </motion.button>
      ) : (
        <div className="mt-8 rounded-3xl bg-sheet p-6 ring-1 ring-grid">
          {placed.size > 0 ? (
            <>
              <p className="font-round text-[22px] font-bold">You're past the lessons so far</p>
              <p className="mt-1 text-ink-soft">
                {firstGap ? (
                  <>
                    Your next skill is <b className="text-ink">{firstGap.name}</b>. Its lesson is still being written.
                  </>
                ) : (
                  "The placement test marked every skill in this course as known."
                )}{" "}
                Replay any lesson from Learn.
              </p>
            </>
          ) : (
            <>
              <p className="font-round text-[22px] font-bold">All {shipped} lessons done</p>
              <p className="mt-1 text-ink-soft">New lessons arrive as they pass verification. Replay any lesson from Learn.</p>
            </>
          )}
          <button type="button" onClick={onOpenLearn} className="mt-4 min-h-[44px] font-round font-semibold text-accent">
            Open Learn
          </button>
        </div>
      )}

      {!placement && (
        <motion.button
          type="button"
          data-testid="open-placement"
          whileTap={{ scale: 0.98 }}
          onClick={onOpenPlacement}
          className="mt-4 flex w-full items-center gap-4 rounded-3xl bg-sheet p-5 text-left ring-2 ring-accent/40"
        >
          <span className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-accent/12 text-accent">
            <svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true">
              <path d="M4 19h16M6 16l4-5 3 3 5-7" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </span>
          <span>
            <span className="block font-round text-[19px] font-semibold">Find your level</span>
            <span className="text-[15px] text-ink-soft">A short placement test. Skip what you already know.</span>
          </span>
        </motion.button>
      )}

      <button
        type="button"
        onClick={onOpenReview}
        className="mt-4 flex w-full items-center justify-between rounded-3xl bg-sheet p-5 text-left ring-1 ring-grid"
      >
        <span>
          <span className="block font-round text-[19px] font-semibold">Review</span>
          <span className="text-[15px] text-ink-soft">{due > 0 ? `${due} skill${due === 1 ? "" : "s"} due` : "Nothing due right now"}</span>
        </span>
        <span className="font-round text-[28px] font-bold tabular-nums text-ink-soft">{due}</span>
      </button>

      <dl className="mt-4 grid grid-cols-2 gap-3">
        <div className="rounded-3xl bg-sheet p-5 ring-1 ring-grid">
          <dt className="text-[15px] text-ink-soft">Solved today</dt>
          <dd className="mt-1 font-round text-[28px] font-bold tabular-nums">{today?.problemsSolved ?? 0}</dd>
        </div>
        <div className="rounded-3xl bg-sheet p-5 ring-1 ring-grid">
          <dt className="text-[15px] text-ink-soft">Lessons done</dt>
          <dd className="mt-1 font-round text-[28px] font-bold tabular-nums">
            {done.size}/{shipped}
          </dd>
        </div>
      </dl>
    </div>
  );
}
