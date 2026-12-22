import { Coordinates, Line, Mafs, MovablePoint, Plot, Point, Text, Theme } from "mafs";
import "mafs/core.css";
import { useEffect, useMemo } from "react";
import { MathText } from "../components/MathText";
import { widgetParams } from "../content/widgets";
import { keyLine, lineThrough, snapTo, type GraphPlotResponse } from "../graders/graphPlot";
import { evaluate } from "../graders/mathjson";
import { curve, fillTex, initialSliders, parseCurve, type SliderResponse } from "../graders/slider";
import { parseSympy } from "../graders/sympyParse";
import { sounds } from "../lib/sound";
import type { StepProps } from "./types";

/**
 * The two Mafs-based interactive steps, in one lazily loaded chunk with Mafs itself.
 * The graph takes the touch (dragging must not scroll the page); the page scrolls
 * from the space around it.
 */

const fmt = (v: number) => String(Math.round(v * 100) / 100);
const tone = (ok: boolean | undefined) => (ok === undefined ? "var(--color-accent)" : ok ? "var(--color-good)" : "var(--color-miss)");

function Grid({ x, y, height = 300, children, onTap }: { x: [number, number]; y: [number, number]; height?: number; children: React.ReactNode; onTap?: (p: [number, number]) => void }) {
  const lo = (r: [number, number]) => (n: number) => (n === 0 || n <= r[0] || n >= r[1] ? "" : fmt(n));
  const span = Math.max(x[1] - x[0], y[1] - y[0]);
  const lines = span > 24 ? 5 : span > 12 ? 2 : 1;
  return (
    <div className="axiom-graph-live rounded-2xl bg-sheet p-2 ring-1 ring-grid" data-testid="interactive-graph">
      <Mafs height={height} pan={false} zoom={false} viewBox={{ x, y, padding: 0 }} preserveAspectRatio={false} onClick={onTap ? (p) => onTap([p[0], p[1]]) : undefined}>
        <Coordinates.Cartesian subdivisions={false} xAxis={{ lines, labels: lo(x) }} yAxis={{ lines, labels: lo(y) }} />
        {children}
      </Mafs>
    </div>
  );
}

// ---------- graphPlot ----------

/** Where to write a reference line's equation: near the right edge for the first line, the left for the second. */
function labelSpot(f: (x: number) => number, view: { x: [number, number]; y: [number, number] }, i: number): [number, number] | null {
  const [x0, x1] = view.x;
  const [y0, y1] = view.y;
  const span = x1 - x0;
  for (let k = 1; k <= 8; k++) {
    const x = i % 2 ? x0 + (k * span) / 10 : x1 - (k * span) / 10;
    const y = f(x);
    if (y > y0 + 0.08 * (y1 - y0) && y < y1 - 0.12 * (y1 - y0)) return [x, y];
  }
  return null;
}

/** "y = -2x + 5" in TeX -> plain text for an SVG label. */
function plainTex(tex: string): string {
  return tex.replace(/\\[,; ]/g, " ").replace(/\\frac\{([^{}]*)\}\{([^{}]*)\}/g, "$1/$2").replace(/[{}]/g, "").replace(/-/g, "\u2212");
}

function startLine(step: StepProps<GraphPlotResponse>["step"]): GraphPlotResponse {
  const key = keyLine(step);
  const tries: GraphPlotResponse[] = [
    [[-2, 0], [2, 0]],
    [[-2, -2], [2, -2]],
    [[-2, 2], [2, 2]],
  ];
  return tries.find((t) => {
    const l = lineThrough(t[0]!, t[1]!)!;
    return Math.abs(l.m - key.m) > 1e-9 || Math.abs(l.b - key.b) > 1e-9;
  })!;
}

export function GraphPlotStep({ step, value, onChange, result }: StepProps<GraphPlotResponse>) {
  const p = widgetParams(step, "graphPlot");
  const locked = result !== null;
  const pts = value ?? [];
  const refs = useMemo(() => p.lines.map((l) => ({ ...l, f: parseSympy(l.sympy), label: plainTex(l.tex) })), [p.lines]);
  const snap = (q: [number, number]): [number, number] => [
    Math.min(p.view.x[1], Math.max(p.view.x[0], snapTo(q[0], p.snap))),
    Math.min(p.view.y[1], Math.max(p.view.y[0], snapTo(q[1], p.snap))),
  ];

  useEffect(() => {
    if (value === null && p.mode === "line") onChange(startLine(step));
  }, [value, p.mode, step, onChange]);

  function tap(q: [number, number]) {
    if (locked || p.mode === "line") return;
    const s = snap(q);
    if (pts.some((o) => o[0] === s[0] && o[1] === s[1])) return;
    sounds.tap();
    // Until all points are down, a tap adds one; after that it moves the nearest.
    if (pts.length < p.count) return onChange([...pts, s]);
    let near = 0;
    pts.forEach((o, i) => {
      if (Math.hypot(o[0] - s[0], o[1] - s[1]) < Math.hypot(pts[near]![0] - s[0], pts[near]![1] - s[1])) near = i;
    });
    onChange(pts.map((o, i) => (i === near ? s : o)));
  }

  const move = (i: number) => (q: [number, number]) => {
    const s = snap(q);
    if (s[0] === pts[i]?.[0] && s[1] === pts[i]?.[1]) return;
    onChange(pts.map((o, j) => (j === i ? s : o)));
  };

  const color = tone(result ? result.correct : undefined);
  const line = p.mode === "line" && pts.length === 2 ? lineThrough(pts[0]!, pts[1]!) : null;
  const help = p.mode === "line" ? "Drag the two dots to set the line." : p.count > 1 ? `Tap the grid to place ${p.count} points; drag to adjust.` : "Tap the grid to place the point; drag to adjust.";

  return (
    <div className="space-y-4">
      <MathText text={step.prompt} className="text-[19px] leading-relaxed" />
      <p className="text-[15px] text-ink-soft">{help}</p>
      <Grid x={p.view.x} y={p.view.y} onTap={p.mode === "points" ? tap : undefined}>
        {refs.map((r, i) => (
          <Plot.OfX key={i} y={(x) => evaluate(r.f, { x })} color="var(--color-ink-soft)" style="dashed" />
        ))}
        {refs.map((r, i) => {
          if (r.tex.includes("^")) return null; // the question names the curve; a label would sit on the axis numbers
          const at = labelSpot((x) => evaluate(r.f, { x }), p.view, i);
          return at ? (
            <Text key={`l${i}`} x={at[0]} y={at[1]} attach={i % 2 ? "ne" : "nw"} attachDistance={10} size={14}>
              {r.label}
            </Text>
          ) : null;
        })}
        {p.mode === "line" && pts.length === 2 && line && <Line.ThroughPoints point1={pts[0]!} point2={pts[1]!} color={color} weight={3} />}
        {pts.map((q, i) =>
          locked ? (
            <Point key={i} x={q[0]} y={q[1]} color={color} />
          ) : (
            <MovablePoint key={i} point={q} onMove={move(i)} constrain={(m) => snap([m[0], m[1]])} color={Theme.indigo} />
          ),
        )}
        {pts.map((q, i) => (
          <Text key={`t${i}`} x={q[0]} y={q[1]} attach="ne" attachDistance={14} size={14}>
            {`(${fmt(q[0])}, ${fmt(q[1])})`}
          </Text>
        ))}
      </Grid>
      {p.mode === "points" && pts.length > 0 && !locked && (
        <button type="button" onClick={() => onChange([])} className="min-h-[44px] rounded-full px-4 font-round text-[16px] font-semibold text-accent" data-testid="graph-clear">
          Clear points
        </button>
      )}
    </div>
  );
}

// ---------- sliderExplore ----------

export function SliderStep({ step, value, onChange, result }: StepProps<SliderResponse>) {
  const p = widgetParams(step, "sliderExplore");
  const f = useMemo(() => parseCurve(step), [step]);
  const vals = value ?? initialSliders(step);
  const locked = result !== null;

  useEffect(() => {
    if (value === null) onChange(initialSliders(step));
  }, [value, step, onChange]);

  const g = curve(f, vals);
  const color = tone(result ? result.correct : undefined);
  const hits = p.targets.map(([x, y]) => Math.abs(g(x) - y) < 1e-6);

  return (
    <div className="space-y-4">
      <MathText text={step.prompt} className="text-[19px] leading-relaxed" />
      <Grid x={p.view.x} y={p.view.y} height={230}>
        <Plot.OfX y={g} color={color} weight={3} />
        {p.targets.map(([x, y], i) => (
          <g key={i} data-testid={`slider-target-${i}`} data-hit={hits[i]}>
            {/* A ring the curve has to pass through; it fills in when hit. */}
            <Point
              x={x}
              y={y}
              color={hits[i] ? "var(--color-good)" : "transparent"}
              svgCircleProps={{ r: 9, style: { stroke: hits[i] ? "var(--color-good)" : "var(--color-ink-soft)", strokeWidth: 3 } }}
            />
          </g>
        ))}
      </Grid>
      <div className="text-center text-[18px]" data-testid="slider-readout">
        <MathText text={`$${fillTex(p.tex, vals)}$`} inline />
      </div>
      <div className="space-y-2">
        {p.sliders.map((s) => (
          <label key={s.name} className="flex min-h-[48px] items-center gap-3">
            <span className="w-16 shrink-0 font-round text-[17px] font-semibold">
              <MathText text={`$${s.name} = ${fmt(vals[s.name] ?? s.start)}$`} inline />
            </span>
            <input
              type="range"
              min={s.min}
              max={s.max}
              step={s.step}
              value={vals[s.name] ?? s.start}
              disabled={locked}
              aria-label={s.name}
              data-testid={`slider-${s.name}`}
              onChange={(e) => onChange({ ...vals, [s.name]: Number(e.target.value) })}
              className="axiom-range min-w-0 flex-1"
            />
          </label>
        ))}
      </div>
    </div>
  );
}
