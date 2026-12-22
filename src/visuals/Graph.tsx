import { type CardinalDirection, Coordinates, Line, Mafs, Plot, Point, Polygon, Text, Vector } from "mafs";
import "mafs/core.css";
import { MathText } from "../components/MathText";
import type { Visual } from "../content/types";
import { evaluate } from "../graders/mathjson";
import { parseSympy } from "../graders/sympyParse";
import { num } from "./frames";

type P = Extract<Visual, { kind: "graph" }>["params"];

const COLORS = ["var(--color-accent)", "var(--color-good)", "var(--color-miss)"];
const RISE = "var(--color-good)";
const RUN = "var(--color-miss)";

const xy = (p: [string, string]): [number, number] => [num(p[0]), num(p[1])];
const fmt = (v: number) => String(Math.round(v * 1000) / 1000);

/**
 * A coordinate graph at one frame of its step-through. Loaded lazily (Mafs is its own
 * chunk). Static: no pan or zoom, and vertical swipes still scroll the page.
 */
export default function Graph({ p, frame, compact = false }: { p: P; frame: number; compact?: boolean }) {
  const f = p.frames[Math.min(frame, p.frames.length - 1)];
  const show = new Set(f?.show ?? []);
  const [X, Y] = p.axes;
  const [sx, sy] = p.view.step;
  // Numbers on the axes, but not at the very edges where they'd be clipped.
  const label = (lo: number, hi: number) => (n: number) => (n === 0 || n <= lo || n >= hi ? "" : fmt(n));
  const lines = p.lines.map((l, i) => ({ ...l, id: `l${i}`, color: COLORS[i % COLORS.length] ?? COLORS[0] }));
  const curves = (p.curves ?? []).map((c, i) => ({ ...c, id: `c${i}`, color: c.dashed ? "var(--color-ink-soft)" : COLORS[0]! }));
  const visibleLines = lines.filter((l) => show.has(l.id));
  const visibleCurves = curves.filter((c) => show.has(c.id));
  const legend = [...visibleCurves.filter((c) => !c.reveal || frame >= p.frames.length - 1), ...visibleLines];
  const [x0, x1] = p.view.x;
  const [y0, y1] = p.view.y;
  // Labels go above a point (below it near the top), and inwards near the sides.
  const attach = (x: number, y: number) =>
    ((y > y1 - (y1 - y0) / 6 ? "s" : "n") + (x > x1 - (x1 - x0) / 4 ? "w" : x < x0 + (x1 - x0) / 4 ? "e" : "")) as CardinalDirection;

  return (
    <div className="axiom-graph" data-testid="graph" data-frame={frame}>
      <Mafs
        height={compact ? 170 : 230}
        pan={false}
        zoom={false}
        viewBox={{ x: p.view.x, y: p.view.y, padding: 0 }}
        preserveAspectRatio={false}
      >
        <Coordinates.Cartesian
          subdivisions={false}
          xAxis={{ lines: sx, labels: label(...p.view.x) }}
          yAxis={{ lines: sy, labels: label(...p.view.y) }}
        />
        <Text x={p.view.x[1]} y={0} attach="nw" attachDistance={8} size={15} svgTextProps={{ fontStyle: "italic" }}>
          {X}
        </Text>
        <Text x={0} y={p.view.y[1] - sy / 3} attach="w" attachDistance={8} size={15} svgTextProps={{ fontStyle: "italic" }}>
          {Y}
        </Text>

        {p.marks.map((m, i) => {
          if (!show.has(`m${i}`)) return null;
          if (m.type === "polygon") {
            return <Polygon key={i} points={m.pts.map(xy)} color="var(--color-accent)" fillOpacity={0.15} />;
          }
          if (m.type === "walk") {
            const [x, y] = xy(m.to);
            return (
              <g key={i}>
                {x !== 0 && <Vector tail={[0, 0]} tip={[x, 0]} color={RUN} weight={3} />}
                {y !== 0 && <Vector tail={[x, 0]} tip={[x, y]} color={RISE} weight={3} />}
              </g>
            );
          }
          const a = xy(m.from);
          const b = xy(m.to);
          if (m.type === "segment") {
            return <Line.Segment key={i} point1={a} point2={b} color="var(--color-accent)" weight={3} style="dashed" />;
          }
          const corner: [number, number] = [b[0], a[1]];
          const run = b[0] - a[0];
          const rise = b[1] - a[1];
          return (
            <g key={i}>
              <Line.Segment point1={a} point2={corner} color={RUN} weight={3} />
              <Line.Segment point1={corner} point2={b} color={RISE} weight={3} />
              <Text x={(a[0] + b[0]) / 2} y={a[1]} attach={rise > 0 ? "s" : "n"} size={14} color={RUN}>
                {`run ${fmt(run)}`}
              </Text>
              <Text x={b[0]} y={(a[1] + b[1]) / 2} attach={run > 0 ? "e" : "w"} size={14} color={RISE}>
                {`rise ${fmt(rise)}`}
              </Text>
            </g>
          );
        })}

        {visibleLines.map((l) => {
          const m = num(l.m);
          const b = num(l.b);
          return <Plot.OfX key={l.id} y={(x) => m * x + b} color={l.color} weight={3} style={l.dashed ? "dashed" : "solid"} />;
        })}

        {visibleCurves.map((c) => {
          const rule = parseSympy(c.expr);
          const domain: [number, number] = [c.from === null ? p.view.x[0] : num(c.from), c.to === null ? p.view.x[1] : num(c.to)];
          return <Plot.OfX key={c.id} y={(x) => evaluate(rule, { x })} domain={domain} color={c.color} weight={3} style={c.dashed ? "dashed" : "solid"} />;
        })}

        {p.points.map((pt, i) => {
          const id = `p${i}`;
          if (!show.has(id)) return null;
          const x = num(pt.x);
          const y = num(pt.y);
          const focus = f?.focus === id;
          return (
            <g key={id}>
              <Point x={x} y={y} color={focus ? "var(--color-accent)" : "var(--color-ink)"} />
              <Text x={x} y={y} attach={attach(x, y)} attachDistance={14} size={14}>
                {pt.label}
              </Text>
            </g>
          );
        })}
      </Mafs>
      {legend.length > 0 && (
        <div className="mt-1.5 flex flex-wrap gap-x-4 gap-y-1 px-1 text-[15px]" data-testid="graph-legend">
          {legend.map((l) => (
            <span key={l.id} className="flex items-center gap-1.5">
              <span className="inline-block h-[3px] w-4 rounded-full" style={{ background: l.color }} />
              <MathText text={`$${l.tex}$`} />
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
