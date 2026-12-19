import { motion } from "framer-motion";
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { MathText } from "./MathText";

type Tool = "pen" | "accent" | "eraser";

export interface Stroke {
  tool: Tool;
  points: number[]; // x0, y0, x1, y1, ... in CSS pixels
}

const WIDTH: Record<Tool, number> = { pen: 2.6, accent: 2.6, eraser: 22 };

function cssVar(name: string): string {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || "#000";
}

function drawStroke(ctx: CanvasRenderingContext2D, s: Stroke, colors: Record<"pen" | "accent", string>) {
  const p = s.points;
  if (p.length < 2) return;
  ctx.globalCompositeOperation = s.tool === "eraser" ? "destination-out" : "source-over";
  ctx.strokeStyle = s.tool === "eraser" ? "#000" : colors[s.tool];
  ctx.fillStyle = ctx.strokeStyle;
  ctx.lineWidth = WIDTH[s.tool];
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  if (p.length === 2) {
    ctx.beginPath();
    ctx.arc(p[0]!, p[1]!, WIDTH[s.tool] / 2, 0, Math.PI * 2);
    ctx.fill();
    return;
  }
  ctx.beginPath();
  ctx.moveTo(p[0]!, p[1]!);
  // Smooth through midpoints so finger writing doesn't look jagged.
  for (let i = 2; i < p.length - 2; i += 2) {
    const mx = (p[i]! + p[i + 2]!) / 2;
    const my = (p[i + 1]! + p[i + 3]!) / 2;
    ctx.quadraticCurveTo(p[i]!, p[i + 1]!, mx, my);
  }
  ctx.lineTo(p[p.length - 2]!, p[p.length - 1]!);
  ctx.stroke();
}

/**
 * A sheet of graph paper over the problem for working it out by finger. The problem stays
 * pinned at the top. Strokes live in the parent so they survive closing and reopening the
 * sheet, until the next problem.
 */
export function ScratchPad({
  prompt,
  strokes,
  onChange,
  onClose,
}: {
  prompt: string;
  strokes: Stroke[];
  onChange: (s: Stroke[]) => void;
  onClose: () => void;
}) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const live = useRef<Stroke | null>(null);
  const [tool, setTool] = useState<Tool>("pen");
  const [size, setSize] = useState({ w: 0, h: 0 });

  const redraw = useCallback(() => {
    const c = canvas.current;
    if (!c) return;
    const ctx = c.getContext("2d");
    if (!ctx) return;
    const dpr = window.devicePixelRatio || 1;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, c.width, c.height);
    const colors = { pen: cssVar("--color-ink"), accent: cssVar("--color-accent") };
    for (const s of strokes) drawStroke(ctx, s, colors);
    if (live.current) drawStroke(ctx, live.current, colors);
  }, [strokes]);

  useLayoutEffect(() => {
    const c = canvas.current;
    if (!c) return;
    const fit = () => {
      const r = c.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      c.width = Math.round(r.width * dpr);
      c.height = Math.round(r.height * dpr);
      setSize({ w: r.width, h: r.height });
    };
    fit();
    const ro = new ResizeObserver(fit);
    ro.observe(c);
    return () => ro.disconnect();
  }, []);

  useEffect(redraw, [redraw, size]);

  function point(e: React.PointerEvent<HTMLCanvasElement>): [number, number] {
    const r = e.currentTarget.getBoundingClientRect();
    return [Math.round((e.clientX - r.left) * 10) / 10, Math.round((e.clientY - r.top) * 10) / 10];
  }

  function down(e: React.PointerEvent<HTMLCanvasElement>) {
    e.preventDefault();
    e.currentTarget.setPointerCapture(e.pointerId);
    live.current = { tool, points: point(e) };
    redraw();
  }
  function move(e: React.PointerEvent<HTMLCanvasElement>) {
    if (!live.current) return;
    const events = e.nativeEvent.getCoalescedEvents?.() ?? [e.nativeEvent];
    const r = e.currentTarget.getBoundingClientRect();
    for (const ev of events) live.current.points.push(ev.clientX - r.left, ev.clientY - r.top);
    redraw();
  }
  function up() {
    if (!live.current) return;
    const s = live.current;
    live.current = null;
    onChange([...strokes, s]);
  }

  return (
    <motion.div
      className="absolute inset-0 z-30 flex flex-col bg-paper"
      data-testid="scratch"
      initial={{ y: "100%" }}
      animate={{ y: 0 }}
      exit={{ y: "100%" }}
      transition={{ type: "spring", stiffness: 380, damping: 38 }}
    >
      <div className="safe-top border-b border-grid bg-sheet/95 px-4 pb-3 pt-2">
        <div className="mx-auto flex max-w-xl items-center justify-between gap-2">
          <span className="font-round text-[15px] font-semibold text-ink-soft">Scratch</span>
          <button
            type="button"
            data-testid="close-scratch"
            onClick={onClose}
            className="min-h-[44px] rounded-full px-4 font-round text-[16px] font-semibold text-accent"
          >
            Back to answer
          </button>
        </div>
        <div className="mx-auto max-h-[22dvh] max-w-xl overflow-y-auto text-[16px] leading-snug">
          <MathText text={prompt} />
        </div>
      </div>

      <canvas
        ref={canvas}
        data-testid="scratch-canvas"
        className="graph-paper block w-full flex-1 touch-none"
        style={{ touchAction: "none" }}
        onPointerDown={down}
        onPointerMove={move}
        onPointerUp={up}
        onPointerCancel={up}
        aria-label="Scratch area. Draw with your finger."
      />

      <div className="safe-bottom border-t border-grid bg-sheet/95">
        <div className="mx-auto flex max-w-xl items-center justify-between gap-1 px-3 py-2">
          <div className="flex gap-1" role="radiogroup" aria-label="Tool">
            <ToolButton label="Pen" active={tool === "pen"} onClick={() => setTool("pen")}>
              <circle cx="12" cy="12" r="5" fill="var(--color-ink)" />
            </ToolButton>
            <ToolButton label="Blue pen" active={tool === "accent"} onClick={() => setTool("accent")}>
              <circle cx="12" cy="12" r="5" fill="var(--color-accent)" />
            </ToolButton>
            <ToolButton label="Eraser" active={tool === "eraser"} onClick={() => setTool("eraser")}>
              <path d="M7 16l7-9 5 4-6 8H9z M5 19h14" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" strokeLinecap="round" />
            </ToolButton>
          </div>
          <div className="flex gap-1">
            <button
              type="button"
              data-testid="scratch-undo"
              disabled={strokes.length === 0}
              onClick={() => onChange(strokes.slice(0, -1))}
              className="min-h-[44px] rounded-full px-4 font-round text-[16px] font-semibold text-ink disabled:opacity-40"
            >
              Undo
            </button>
            <button
              type="button"
              data-testid="scratch-clear"
              disabled={strokes.length === 0}
              onClick={() => onChange([])}
              className="min-h-[44px] rounded-full px-4 font-round text-[16px] font-semibold text-miss disabled:opacity-40"
            >
              Clear
            </button>
          </div>
        </div>
      </div>
    </motion.div>
  );
}

function ToolButton({ label, active, onClick, children }: { label: string; active: boolean; onClick: () => void; children: React.ReactNode }) {
  return (
    <button
      type="button"
      role="radio"
      aria-checked={active}
      aria-label={label}
      onClick={onClick}
      className={`grid h-11 w-11 place-items-center rounded-full ${active ? "bg-accent/15 ring-2 ring-accent" : ""}`}
    >
      <svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true">
        {children}
      </svg>
    </button>
  );
}
