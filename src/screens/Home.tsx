import { motion } from "framer-motion";
import { Logo } from "../components/Logo";
import { reviewsDue, streakState } from "../lib/progress";
import { heatmap } from "../lib/streak";
import { useSettings } from "../lib/settings";
import { useLive } from "../lib/useLive";
import { useCourseProgress } from "../lib/useProgress";
import { ContentStore } from "../content/store";
import { db } from "../db/db";
import { localDay } from "../lib/dates";

export function Home({
  onOpenLesson,
  onStartReview,
  onOpenLearn,
  onOpenPlacement,
}: {
  onOpenLesson: (id: string) => void;
  onStartReview: () => void;
  onOpenLearn: () => void;
  onOpenPlacement: () => void;
}) {
  const { next, done, ordered, placed, placement } = useCourseProgress();
  const firstGap = ordered.find((s) => !done.has(s.id) && !placed.has(s.id));
  const streakInfo = useLive(streakState, [], { current: 0, longest: 0, charges: 0, covered: [] });
  const streak = streakInfo.current;
  const history = useLive(() => db.dailyActivity.toArray(), [], []);
  const due = useLive(() => reviewsDue(), [], 0);
  const today = useLive(async () => (await db.dailyActivity.get(localDay())) ?? null, [], null);
  const goal = useSettings().dailyGoal;
  const solved = today?.problemsSolved ?? 0;
  const shipped = ordered.filter((s) => s.hasLesson).length;
  // The tile counts the course you're in, so a new course doesn't make the old one look unfinished.
  const courseId = next && ContentStore.courseOf(next.id);
  const inCourse = ordered.filter((s) => s.hasLesson && (!courseId || ContentStore.courseOf(s.id) === courseId));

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
          {streakInfo.charges > 0 && (
            <span className="ml-1 flex gap-0.5" data-testid="charges" aria-label={`${streakInfo.charges} streak charge${streakInfo.charges === 1 ? "" : "s"}`}>
              {Array.from({ length: streakInfo.charges }, (_, i) => (
                <svg key={i} width="12" height="14" viewBox="0 0 12 14" aria-hidden="true">
                  <path d="M6 1l4.5 1.8v3.6c0 3-2 5.2-4.5 6.4C3.5 11.6 1.5 9.4 1.5 6.4V2.8z" fill="var(--color-accent)" />
                </svg>
              ))}
            </span>
          )}
        </div>
      </header>

      {due > 0 && (
        <motion.button
          type="button"
          data-testid="home-review"
          whileTap={{ scale: 0.98 }}
          onClick={onStartReview}
          className="mt-8 block w-full rounded-3xl bg-accent p-6 text-left text-accent-ink"
        >
          <span className="text-[15px] opacity-80">Spaced review</span>
          <span className="mt-1 block font-round text-[28px] font-bold leading-tight">Review ({due} due)</span>
          <span className="mt-6 inline-flex min-h-[44px] items-center rounded-full bg-accent-ink px-5 font-round text-accent text-[17px] font-semibold">
            Start review
          </span>
        </motion.button>
      )}

      {next ? (
        <motion.button
          type="button"
          data-testid="continue-lesson"
          whileTap={{ scale: 0.98 }}
          onClick={() => onOpenLesson(next.id)}
          className={
            due > 0
              ? "mt-4 flex w-full items-center justify-between rounded-3xl bg-sheet p-5 text-left ring-1 ring-grid"
              : "mt-8 block w-full rounded-3xl bg-accent p-6 text-left text-accent-ink"
          }
        >
          {due > 0 ? (
            <>
              <span>
                <span className="block text-[15px] text-ink-soft">Up next</span>
                <span className="block font-round text-[19px] font-semibold">{next.name}</span>
              </span>
              <span className="font-round text-[16px] font-semibold text-accent">Continue</span>
            </>
          ) : (
            <>
          <span className="text-[15px] opacity-80">{done.size === 0 && placed.size === 0 ? "Start here" : "Up next"}</span>
          <span className="mt-1 block font-round text-[26px] font-bold leading-tight">{next.name}</span>
          <span className="mt-6 inline-flex min-h-[44px] items-center rounded-full bg-accent-ink px-5 font-round text-accent text-[17px] font-semibold">
            {done.size === 0 ? "Start lesson" : "Continue"}
          </span>
            </>
          )}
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

      <dl className="mt-4 grid grid-cols-2 gap-3">
        <div className="rounded-3xl bg-sheet p-5 ring-1 ring-grid">
          <dt className="text-[15px] text-ink-soft">Solved today</dt>
          <dd className="mt-1 font-round text-[28px] font-bold tabular-nums" data-testid="solved-today">
            {solved}
            <span className="text-[17px] font-semibold text-ink-soft">/{goal}</span>
          </dd>
          <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-grid" aria-hidden="true">
            <div className={`h-full rounded-full transition-[width] ${solved >= goal ? "bg-good" : "bg-accent"}`} style={{ width: `${Math.min(1, solved / goal) * 100}%` }} />
          </div>
        </div>
        <div className="rounded-3xl bg-sheet p-5 ring-1 ring-grid">
          <dt className="text-[15px] text-ink-soft">Lessons done</dt>
          <dd className="mt-1 font-round text-[28px] font-bold tabular-nums">
            {inCourse.filter((s) => done.has(s.id)).length}/{inCourse.length}
          </dd>
        </div>
      </dl>

      <section className="mt-4 rounded-3xl bg-sheet p-5 ring-1 ring-grid" aria-labelledby="activity-title">
        <div className="flex items-baseline justify-between">
          <h2 id="activity-title" className="text-[15px] text-ink-soft">Last 12 weeks</h2>
          <span className="text-[14px] text-ink-soft">Longest streak {streakInfo.longest}</span>
        </div>
        <Heatmap history={history} />
      </section>
    </div>
  );
}

const HEAT = ["bg-grid/60", "bg-accent/25", "bg-accent/50", "bg-accent/75", "bg-accent"];

function Heatmap({ history }: { history: Parameters<typeof heatmap>[0] }) {
  const cols = heatmap(history, localDay());
  return (
    <div className="mt-3 flex justify-between gap-[3px]" data-testid="heatmap" role="img" aria-label="Activity over the last 12 weeks">
      {cols.map((col, i) => (
        <div key={i} className="flex flex-1 flex-col gap-[3px]">
          {col.map((c) => (
            <div key={c.day} title={`${c.day}: ${c.count}`} className={`aspect-square w-full rounded-[4px] ${HEAT[c.level]}`} />
          ))}
        </div>
      ))}
    </div>
  );
}
