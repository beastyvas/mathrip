import { motion } from "framer-motion";
import { ContentStore } from "../content/store";
import { db } from "../db/db";
import { dueStates } from "../lib/progress";
import { PASS_MARK } from "../lib/review";
import { useLive } from "../lib/useLive";
import { useCourseProgress } from "../lib/useProgress";

function relativeDay(ts: number): string {
  const days = Math.round((ts - Date.now()) / 86_400_000);
  if (days <= 0) return "now";
  if (days === 1) return "tomorrow";
  return `in ${days} days`;
}

export function Review({ onStart, onStartUnit }: { onStart: () => void; onStartUnit: (unitId: string) => void }) {
  const due = useLive(() => dueStates(), [], []);
  const states = useLive(() => db.skillStates.toArray(), [], []);
  const { done, placed, reviewBest } = useCourseProgress();
  const tracked = states.filter((s) => ContentStore.hasReview(s.skillId)).sort((a, b) => a.due - b.due);
  const upcoming = tracked.find((s) => s.due > Date.now());
  const count = Math.min(15, due.length);
  const units = ContentStore.course.units.filter((u) => u.skills.some((id) => ContentStore.hasReview(id) && (done.has(id) || placed.has(id))));

  return (
    <div className="scroll-area h-full px-5 pb-8">
      <h1 className="pt-4 font-round text-[32px] font-bold">Review</h1>

      <div className="mt-6 rounded-3xl bg-sheet p-6 ring-1 ring-grid">
        <p className="font-round text-[22px] font-semibold" data-testid="due-count">
          {count > 0 ? `${count} skill${count === 1 ? "" : "s"} due` : "Nothing due right now"}
        </p>
        <p className="mt-1 text-[16px] text-ink-soft">
          {count > 0
            ? "A short mixed set: a few problems per skill, shuffled so you have to recall each method."
            : tracked.length === 0
              ? "Finish a lesson to start its review cycle. Skills come back right before you'd forget them."
              : upcoming
                ? `Next skill comes back ${relativeDay(upcoming.due)}.`
                : ""}
        </p>
        {count > 0 && (
          <motion.button
            type="button"
            data-testid="start-review"
            whileTap={{ scale: 0.98 }}
            onClick={onStart}
            className="mt-5 min-h-[52px] w-full rounded-2xl bg-accent font-round text-[18px] font-semibold text-accent-ink"
          >
            Start review
          </motion.button>
        )}
      </div>

      {units.length > 0 && (
        <section className="mt-8">
          <h2 className="font-round text-[20px] font-semibold">Unit reviews</h2>
          <p className="mt-1 text-[15px] text-ink-soft">12 mixed problems. Score {Math.round(PASS_MARK * 100)}% to open the next unit.</p>
          <div className="mt-3 space-y-2">
            {units.map((u) => {
              const best = reviewBest.get(u.id);
              return (
                <button
                  key={u.id}
                  type="button"
                  data-testid={`unit-review-${u.id}`}
                  onClick={() => onStartUnit(u.id)}
                  className="flex min-h-[60px] w-full items-center justify-between rounded-2xl bg-sheet px-4 py-3 text-left ring-1 ring-grid active:opacity-80"
                >
                  <span className="font-round text-[17px] font-semibold">{u.title}</span>
                  <span className={`text-[15px] ${best !== undefined && best >= PASS_MARK ? "font-semibold text-good" : "text-ink-soft"}`}>
                    {best === undefined ? "Not taken" : `Best ${Math.round(best * 100)}%`}
                  </span>
                </button>
              );
            })}
          </div>
        </section>
      )}

      {tracked.length > 0 && (
        <section className="mt-8">
          <h2 className="font-round text-[20px] font-semibold">Skills</h2>
          <ul className="mt-3 divide-y divide-grid rounded-2xl bg-sheet ring-1 ring-grid">
            {tracked.map((s) => (
              <li key={s.skillId} className="flex items-center justify-between gap-3 px-4 py-3" data-testid={`skill-${s.skillId}`}>
                <span>
                  <span className="block text-[16px] font-semibold">{ContentStore.skill(s.skillId)?.name ?? s.skillId}</span>
                  <span className="text-[14px] text-ink-soft">
                    Level {s.difficulty} · mastery {Math.round(s.masteryScore * 100)}%
                  </span>
                </span>
                <span className={`shrink-0 text-[14px] ${s.due <= Date.now() ? "font-semibold text-accent" : "text-ink-soft"}`}>{relativeDay(s.due)}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
