import { AnimatePresence, motion } from "framer-motion";
import { useState } from "react";
import { ContentStore } from "../content/store";
import type { UnitGate } from "../lib/gating";
import type { TileStatus } from "../lib/path";
import { useCourseProgress } from "../lib/useProgress";

const ROW = 92;
// Lessons are plotted as points on a gently rising line across the grid.
const X = [0.22, 0.42, 0.62, 0.78, 0.6, 0.38];

export function Learn({ onOpenLesson, onOpenUnitReview }: { onOpenLesson: (skillId: string) => void; onOpenUnitReview: (unitId: string) => void }) {
  const { statuses, next: current, gates } = useCourseProgress();
  const { course } = ContentStore;
  const [ahead, setAhead] = useState<string | null>(null);
  // Opens on the course you're in; past every lesson, that's the last one with lessons.
  const [picked, setPicked] = useState<string | null>(null);
  const lastShipped = course.units.filter((u) => u.skills.some((id) => ContentStore.hasLesson(id))).at(-1)?.course;
  const courseId = picked ?? (current ? ContentStore.courseOf(current.id) : lastShipped);

  return (
    <div className="scroll-area h-full px-5 pb-8">
      <h1 className="pt-4 font-round text-[32px] font-bold leading-tight">{course.courses.find((c) => c.id === courseId)?.title}</h1>
      <div className="mt-3 flex rounded-2xl bg-sheet p-1 ring-1 ring-grid" role="group" aria-label="Course">
        {course.courses.map((c) => (
          <button
            key={c.id}
            type="button"
            aria-pressed={c.id === courseId}
            data-testid={`course-${c.id}`}
            onClick={() => setPicked(c.id)}
            className={`min-h-[44px] flex-1 rounded-xl px-1 font-round text-[15px] font-semibold ${c.id === courseId ? "bg-accent text-accent-ink" : "text-ink-soft"}`}
          >
            {c.title}
          </button>
        ))}
      </div>
      {course.units.filter((unit) => unit.course === courseId).map((unit, u) => {
        const height = unit.skills.length * ROW;
        const pts = unit.skills.map((_, i) => ({ x: X[(i + u * 2) % X.length]!, y: i * ROW + ROW / 2 }));
        return (
          <section key={unit.id} className="mt-8" aria-labelledby={`unit-${unit.id}`}>
            <h2 id={`unit-${unit.id}`} className="font-round text-[20px] font-semibold">
              {unit.title}
            </h2>
            <UnitGateNote gate={gates.get(unit.id)} hasLessons={unit.skills.some((id) => ContentStore.hasLesson(id))} onReview={onOpenUnitReview} />
            <div className="relative mt-2" style={{ height }}>
              <svg className="absolute inset-0 h-full w-full" viewBox={`0 0 100 ${height}`} preserveAspectRatio="none" aria-hidden="true">
                <polyline
                  points={pts.map((p) => `${p.x * 100},${p.y}`).join(" ")}
                  fill="none"
                  stroke="var(--color-accent)"
                  strokeOpacity="0.35"
                  strokeWidth="2.5"
                  vectorEffect="non-scaling-stroke"
                  strokeDasharray="1 7"
                  strokeLinecap="round"
                />
              </svg>
              {unit.skills.map((id, i) => {
                const skill = ContentStore.skill(id)!;
                const status = statuses.get(id) ?? "soon";
                const p = pts[i]!;
                const labelLeft = p.x > 0.5;
                return (
                  <div
                    key={id}
                    className="absolute flex items-center gap-3"
                    style={{
                      top: p.y - 32,
                      left: `${p.x * 100}%`,
                      transform: "translateX(-32px)",
                      flexDirection: labelLeft ? "row-reverse" : "row",
                      ...(labelLeft ? { transform: "translateX(calc(-100% + 32px))" } : {}),
                    }}
                  >
                    <Tile status={status} name={skill.name} onOpen={() => (status === "locked" ? setAhead(id) : onOpenLesson(id))} testId={`tile-${id}`} />
                    <span className={`max-w-[9.5rem] text-[14px] leading-tight ${labelLeft ? "text-right" : ""} ${status === "locked" || status === "soon" ? "text-ink-soft" : "text-ink"}`}>
                      {skill.name}
                    </span>
                  </div>
                );
              })}
            </div>
          </section>
        );
      })}
      <AnimatePresence>
        {ahead && (
          <SkipAhead
            key="skip"
            name={ContentStore.skill(ahead)!.name}
            current={current?.name}
            unitClosed={ContentStore.course.units.some((u) => u.skills.includes(ahead) && gates.get(u.id)?.open === false)}
            onStart={() => {
              const id = ahead;
              setAhead(null);
              onOpenLesson(id);
            }}
            onClose={() => setAhead(null)}
          />
        )}
      </AnimatePresence>
    </div>
  );
}

function UnitGateNote({ gate, hasLessons, onReview }: { gate: UnitGate | undefined; hasLessons: boolean; onReview: (unitId: string) => void }) {
  if (!gate || gate.open || !hasLessons) return null;
  const names = gate.missing.map((id) => ContentStore.skill(id)?.name ?? id);
  const prev = ContentStore.course.units.find((u) => u.id === gate.previousUnitId);
  return (
    <div className="mt-2 rounded-2xl bg-sheet p-4 text-[15px] ring-1 ring-grid" data-testid={`unit-gate-${gate.unitId}`}>
      <p className="text-ink-soft">
        Opens when you've mastered {names.length <= 2 ? names.join(" and ") : `${names.slice(0, 2).join(", ")} and ${names.length - 2} more`} in review
        {prev ? `, or score 85% on the ${prev.title} unit review` : ""}.
      </p>
      {prev && (
        <button type="button" onClick={() => onReview(prev.id)} className="mt-2 min-h-[44px] font-round font-semibold text-accent">
          Take the unit review
        </button>
      )}
    </div>
  );
}

function SkipAhead({
  name,
  current,
  unitClosed,
  onStart,
  onClose,
}: {
  name: string;
  current?: string;
  unitClosed: boolean;
  onStart: () => void;
  onClose: () => void;
}) {
  return (
    <motion.div className="fixed inset-0 z-40 flex items-end" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
      <button type="button" aria-label="Close" className="absolute inset-0 bg-black/30" onClick={onClose} />
      <motion.div
        role="dialog"
        aria-modal="true"
        aria-labelledby="skip-title"
        data-testid="skip-ahead"
        className="safe-bottom relative w-full rounded-t-3xl bg-sheet px-5 pt-5 shadow-2xl"
        initial={{ y: "100%" }}
        animate={{ y: 0 }}
        exit={{ y: "100%" }}
        transition={{ type: "spring", damping: 30, stiffness: 320 }}
      >
        <h2 id="skip-title" className="font-round text-[22px] font-semibold">Skip ahead to {name}?</h2>
        <p className="mt-2 text-[16px] text-ink-soft">
          {unitClosed
            ? "This unit opens once the one before it is solid in review."
            : current
              ? `It builds on earlier lessons, starting with ${current}.`
              : "It builds on earlier lessons."}{" "}
          You can jump in now and go back if it gets rough.
        </p>
        <div className="mt-5 flex flex-col gap-2 pb-4">
          <button type="button" data-testid="skip-ahead-start" onClick={onStart} className="h-12 rounded-2xl bg-accent font-semibold text-accent-ink active:opacity-80">
            Start anyway
          </button>
          <button type="button" onClick={onClose} className="h-12 rounded-2xl font-semibold text-accent active:opacity-70">
            Not now
          </button>
        </div>
      </motion.div>
    </motion.div>
  );
}

function Tile({ status, name, onOpen, testId }: { status: TileStatus; name: string; onOpen: () => void; testId: string }) {
  const open = status !== "soon";
  const style: Record<TileStatus, string> = {
    available: "bg-accent text-accent-ink shadow-[0_0_0_6px_color-mix(in_srgb,var(--color-accent)_22%,transparent)]",
    done: "bg-good text-white dark:text-paper",
    placed: "bg-sheet text-good ring-2 ring-good",
    locked: "bg-sheet text-ink-soft ring-1 ring-grid",
    soon: "bg-paper text-ink-soft/60 ring-1 ring-dashed ring-grid",
  };
  return (
    <motion.button
      type="button"
      data-testid={testId}
      data-status={status}
      aria-label={`${name}: ${status === "soon" ? "coming soon" : status === "placed" ? "already known" : status}`}
      disabled={!open}
      whileTap={open ? { scale: 0.92 } : undefined}
      onClick={onOpen}
      className={`grid h-16 w-16 shrink-0 place-items-center rounded-full ${style[status]}`}
    >
      {status === "done" || status === "placed" ? (
        <svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M5 12.5l4.5 4.5L19 7.5" stroke="currentColor" strokeWidth="2.8" fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      ) : status === "available" ? (
        <svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M8 5.5v13l10.5-6.5z" fill="currentColor" />
        </svg>
      ) : (
        <span className="block h-3 w-3 rounded-full bg-current opacity-50" />
      )}
    </motion.button>
  );
}
