import { motion } from "framer-motion";
import { ContentStore } from "../content/store";
import type { TileStatus } from "../lib/path";
import { useCourseProgress } from "../lib/useProgress";

const ROW = 92;
// Lessons are plotted as points on a gently rising line across the grid.
const X = [0.22, 0.42, 0.62, 0.78, 0.6, 0.38];

export function Learn({ onOpenLesson }: { onOpenLesson: (skillId: string) => void }) {
  const { statuses } = useCourseProgress();
  const { course } = ContentStore;

  return (
    <div className="scroll-area h-full px-5 pb-8">
      <h1 className="pt-4 font-round text-[32px] font-bold leading-tight">{course.title}</h1>
      {course.units.map((unit, u) => {
        const height = unit.skills.length * ROW;
        const pts = unit.skills.map((_, i) => ({ x: X[(i + u * 2) % X.length]!, y: i * ROW + ROW / 2 }));
        return (
          <section key={unit.id} className="mt-8" aria-labelledby={`unit-${unit.id}`}>
            <h2 id={`unit-${unit.id}`} className="font-round text-[20px] font-semibold">
              {unit.title}
            </h2>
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
                    <Tile status={status} name={skill.name} onOpen={() => onOpenLesson(id)} testId={`tile-${id}`} />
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
    </div>
  );
}

function Tile({ status, name, onOpen, testId }: { status: TileStatus; name: string; onOpen: () => void; testId: string }) {
  const open = status === "done" || status === "placed" || status === "available";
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
