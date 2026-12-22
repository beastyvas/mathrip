import { motion } from "framer-motion";
import { lazy, Suspense, useState } from "react";
import { MathText } from "../components/MathText";
import type { Visual } from "../content/types";
import { common, fmt, fracTex, frames, positions, running } from "./frames";

const Graph = lazy(() => import("./Graph"));

type Kind<K extends Visual["kind"]> = Extract<Visual, { kind: K }>["params"];

const W = 340;

/** The picture alone, at a given frame (0 = the setup the question shows). */
export function VisualFigure({ visual, frame, question = false }: { visual: Visual; frame: number; question?: boolean }) {
  switch (visual.kind) {
    case "numberLine":
      return <NumberLine p={visual.params} frame={frame} compact={question} />;
    case "signs":
      return <Signs p={visual.params} frame={frame} />;
    case "exprSteps":
      return <ExprSteps p={visual.params} frame={frame} />;
    case "algebraSteps":
      return <AlgebraSteps p={visual.params} frame={frame} />;
    case "polyArea":
      return <PolyArea p={visual.params} frame={frame} compact={question} />;
    case "fractionBars":
      return <FractionBars p={visual.params} frame={frame} />;
    case "percentBar":
      return <PercentBar p={visual.params} frame={frame} />;
    case "graph":
      return (
        <Suspense fallback={<div className={question ? "h-[170px]" : "h-[230px]"} />}>
          <Graph p={visual.params} frame={frame} compact={question} />
        </Suspense>
      );
  }
}

/** The setup picture shown with the question. */
export function QuestionVisual({ visual }: { visual: Visual }) {
  return (
    <div className="rounded-2xl bg-sheet px-3 py-3 ring-1 ring-grid" data-testid="visual" data-kind={visual.kind}>
      <VisualFigure visual={visual} frame={0} question />
    </div>
  );
}

/** The step-through solution in the "Why?" panel: picture, caption, Back / Next. */
export function Walkthrough({ visual }: { visual: Visual }) {
  const caps = frames(visual);
  const [frame, setFrame] = useState(0);
  const last = caps.length - 1;
  return (
    <div className="rounded-2xl bg-sheet p-3" data-testid="walkthrough" data-frame={frame} data-frames={caps.length}>
      <VisualFigure visual={visual} frame={frame} />
      <motion.div key={frame} initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} className="mt-2 min-h-[48px] text-[16px]" data-testid="walkthrough-caption">
        <MathText text={caps[frame] ?? ""} />
      </motion.div>
      <div className="mt-1 flex items-center justify-between">
        <button
          type="button"
          data-testid="walkthrough-back"
          disabled={frame === 0}
          onClick={() => setFrame(frame - 1)}
          className="min-h-[44px] min-w-[72px] rounded-full px-3 font-round text-[16px] font-semibold text-accent disabled:opacity-30"
        >
          Back
        </button>
        <div className="flex gap-1.5" aria-label={`Step ${frame + 1} of ${caps.length}`}>
          {caps.map((_, i) => (
            <span key={i} className={`h-2 w-2 rounded-full ${i <= frame ? "bg-accent" : "bg-grid"}`} />
          ))}
        </div>
        <button
          type="button"
          data-testid="walkthrough-next"
          disabled={frame === last}
          onClick={() => setFrame(frame + 1)}
          className="min-h-[44px] min-w-[72px] rounded-full bg-accent px-4 font-round text-[16px] font-semibold text-accent-ink disabled:opacity-30"
        >
          Next
        </button>
      </div>
    </div>
  );
}

// ---------- number line ----------

function NumberLine({ p, frame, compact }: { p: Kind<"numberLine">; frame: number; compact: boolean }) {
  const pos = positions(p.start, p.moves);
  const shown = pos.slice(0, frame + 1);
  let lo = Math.min(0, ...pos) - 1;
  let hi = Math.max(0, ...pos) + 1;
  if (hi - lo < 10) {
    const pad = (10 - (hi - lo)) / 2;
    lo = Math.floor(lo - pad);
    hi = Math.ceil(hi + pad);
  }
  const span = hi - lo;
  const x = (v: number) => 16 + ((v - lo) / span) * (W - 32);
  const tickStep = span > 40 ? 5 : 1;
  const labelStep = span > 14 ? 5 : span > 8 ? 2 : 1;
  const ticks: number[] = [];
  for (let v = Math.ceil(lo / tickStep) * tickStep; v <= hi; v += tickStep) ticks.push(v);
  const axisY = 78;
  const hops = shown.slice(1).map((to, i) => ({ from: shown[i] ?? 0, to }));
  return (
    <svg viewBox={compact ? `0 56 ${W} 48` : `0 0 ${W} 104`} className="block w-full" role="img" aria-label={`Number line at ${fmt(shown.at(-1) ?? 0)}`}>
      <line x1={8} x2={W - 8} y1={axisY} y2={axisY} className="stroke-ink-soft" strokeWidth={1.5} />
      {ticks.map((v) => (
        <g key={v}>
          <line x1={x(v)} x2={x(v)} y1={axisY - (v === 0 ? 7 : 4)} y2={axisY + (v === 0 ? 7 : 4)} className={v === 0 ? "stroke-ink" : "stroke-ink-soft"} strokeWidth={v === 0 ? 2 : 1} />
          {v % labelStep === 0 && (
            <text x={x(v)} y={axisY + 20} textAnchor="middle" className={`text-[11px] ${v === 0 ? "fill-ink font-semibold" : "fill-ink-soft"}`}>
              {fmt(v)}
            </text>
          )}
        </g>
      ))}
      {hops.map((h, i) => {
        const x1 = x(h.from);
        const x2 = x(h.to);
        const lift = Math.min(46, 16 + Math.abs(x2 - x1) * 0.35);
        const latest = i === hops.length - 1;
        return (
          <g key={i}>
            <motion.path
              d={`M ${x1} ${axisY - 4} Q ${(x1 + x2) / 2} ${axisY - lift * 2} ${x2} ${axisY - 4}`}
              fill="none"
              strokeWidth={2.5}
              strokeLinecap="round"
              className={latest ? "stroke-accent" : "stroke-ink-soft"}
              initial={{ pathLength: 0 }}
              animate={{ pathLength: 1 }}
              transition={{ duration: 0.45, ease: "easeOut" }}
            />
            <path
              d={`M ${x2} ${axisY - 4} l ${x2 > x1 ? -7 : 7} -6 M ${x2} ${axisY - 4} l ${x2 > x1 ? -7 : 7} 2`}
              className={latest ? "stroke-accent" : "stroke-ink-soft"}
              strokeWidth={2}
              strokeLinecap="round"
            />
            <text x={(x1 + x2) / 2} y={axisY - lift - 6} textAnchor="middle" className={`text-[12px] font-semibold ${latest ? "fill-accent" : "fill-ink-soft"}`}>
              {h.to > h.from ? `+${fmt(h.to - h.from)}` : `−${fmt(h.from - h.to)}`}
            </text>
          </g>
        );
      })}
      {shown.map((v, i) => {
        const current = i === shown.length - 1;
        return (
          <motion.circle
            key={i}
            cx={x(v)}
            cy={axisY}
            r={current ? 6.5 : 4.5}
            className={current ? "fill-accent" : "fill-ink-soft"}
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: i === 0 ? 0 : 0.35 }}
          />
        );
      })}
    </svg>
  );
}

// ---------- signs ----------

function Signs({ p, frame }: { p: Kind<"signs">; frame: number }) {
  const run = running(p.terms);
  const done = frame; // terms folded in so far, beyond the first
  const cur = run[done] ?? 0;
  return (
    <div className="space-y-3" role="img" aria-label="Sign tracker">
      <div className="flex flex-wrap items-center justify-center gap-1.5">
        {p.terms.map((t, i) => {
          const neg = t.value < 0;
          const active = frame > 0 && i <= done;
          return (
            <div key={i} className="flex items-center gap-1.5">
              {t.op && <span className="font-round text-[20px] text-ink-soft">{t.op === "/" ? "÷" : "×"}</span>}
              <div
                className={`flex min-w-[48px] flex-col items-center rounded-xl px-2 py-1 ring-2 transition-colors ${
                  neg ? "bg-miss-wash ring-miss/60" : "bg-good-wash ring-good/50"
                } ${active ? "" : frame > 0 ? "opacity-40" : ""}`}
              >
                <span className={`font-round text-[13px] font-bold ${neg ? "text-miss" : "text-good"}`}>{neg ? "−" : "+"}</span>
                <span className="font-round text-[18px] font-semibold">{fmt(Math.abs(t.value))}</span>
              </div>
            </div>
          );
        })}
      </div>
      {frame > 0 && (
        <motion.div key={frame} initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} className="flex items-center justify-center gap-2">
          <span className="text-[14px] text-ink-soft">so far</span>
          <span className={`rounded-xl px-3 py-1 font-round text-[20px] font-bold ${cur < 0 ? "bg-miss-wash text-miss" : "bg-good-wash text-good"}`}>
            {fmt(cur).replace("-", "−")}
          </span>
        </motion.div>
      )}
    </div>
  );
}

// ---------- order of operations ----------

function ExprSteps({ p, frame }: { p: Kind<"exprSteps">; frame: number }) {
  return (
    <div className="space-y-1.5 text-center text-[18px]">
      {p.steps.slice(0, frame + 1).map((s, i) => (
        <motion.div key={i} initial={{ opacity: 0, y: -6 }} animate={{ opacity: 1, y: 0 }} className={i === frame ? "" : "opacity-50"}>
          <MathText text={`$${i > 0 ? "= " : ""}${s}$`} inline />
        </motion.div>
      ))}
    </div>
  );
}

// ---------- algebra: one move per line ----------

function AlgebraSteps({ p, frame }: { p: Kind<"algebraSteps">; frame: number }) {
  return (
    <div className="space-y-1.5 text-center text-[19px]" data-testid="algebra-steps">
      {p.lines.slice(0, frame + 1).map((l, i) => (
        <motion.div
          key={i}
          initial={{ opacity: 0, y: -6 }}
          animate={{ opacity: 1, y: 0 }}
          className={`rounded-xl px-2 py-1 ${i === frame ? "bg-accent/10" : "opacity-50"}`}
        >
          <MathText text={`$${l.tex}$`} inline />
        </motion.div>
      ))}
    </div>
  );
}

// ---------- the box for multiplying and factoring ----------

/**
 * Multiplying: sides first, then one row of boxes per frame, then all of them together.
 * Factoring runs it backwards: two corners, then the middle boxes, then the sides.
 */
function PolyArea({ p, frame, compact }: { p: Kind<"polyArea">; frame: number; compact: boolean }) {
  const factor = p.mode === "factor";
  const complete = p.mode === "complete"; // a square with its last corner missing
  const adding = p.mode === "multiply" && frame > p.rows.length;
  const side = (tex: string, key: string, tone: string, sides: boolean) => (
    <div key={key} className={`grid place-items-center text-[18px] ${tone}`}>
      {sides ? <MathText text={`$${tex}$`} inline /> : <span className="font-round font-bold text-ink-soft">?</span>}
    </div>
  );
  return (
    <div
      className="mx-auto grid max-w-[300px] gap-1.5"
      style={{ gridTemplateColumns: `44px repeat(${p.cols.length}, minmax(0, 1fr))`, gridTemplateRows: compact ? `24px repeat(${p.rows.length}, 38px)` : `28px repeat(${p.rows.length}, 48px)` }}
      role="img"
      aria-label={complete ? "Square with a missing corner" : factor ? "Factoring box" : "Multiplication box"}
      data-testid="poly-area"
    >
      <div />
      {p.cols.map((c, j) => side(c, `c${j}`, "text-accent", complete ? j === 0 || frame >= 1 : !factor || frame >= 2))}
      {p.rows.map((r, i) => [
        side(r, `r${i}`, "text-good", complete ? i === 0 || frame >= 1 : !factor || frame >= 2),
        ...p.cols.map((_, j) => {
          const middle = i !== j;
          const shown = complete ? frame >= i + j : factor ? !middle || frame >= 1 : frame > i;
          const hot = complete ? frame > 0 && frame === i + j : factor ? (frame === 1 ? middle : false) : adding || frame === i + 1;
          return (
            <div
              key={`${i}-${j}`}
              className={`grid place-items-center rounded-xl text-[18px] ring-1 transition-colors ${hot ? "bg-accent/15 ring-accent/50" : "bg-paper ring-grid"}`}
            >
              {shown && (
                <motion.span initial={{ opacity: 0, scale: 0.8 }} animate={{ opacity: 1, scale: 1 }}>
                  <MathText text={`$${p.cells[i]?.[j] ?? ""}$`} inline />
                </motion.span>
              )}
            </div>
          );
        }),
      ])}
    </div>
  );
}

// ---------- fractions ----------

/** One bar cut into `pieces`, with coloured runs of pieces from the left. */
function Bar({ pieces, runs, width = 260 }: { pieces: number; runs: Run[]; width?: number }) {
  const h = 30;
  const pw = width / pieces;
  let at = 0;
  return (
    <svg viewBox={`0 0 ${width + 4} ${h + 4}`} className="block w-full max-w-[264px]" aria-hidden>
      <defs>
        <pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="6" className="stroke-miss" strokeWidth="2" />
        </pattern>
      </defs>
      {runs.map((r, i) => {
        const x = 2 + at * pw;
        at += r.n;
        return r.hatch ? (
          <rect key={i} x={x} y={2} width={r.n * pw} height={h} fill="url(#hatch)" opacity={0.6} />
        ) : (
          <motion.rect key={i} x={x} y={2} width={r.n * pw} height={h} className={r.className} initial={{ opacity: 0 }} animate={{ opacity: 1 }} />
        );
      })}
      {pieces <= 40 &&
        Array.from({ length: pieces - 1 }, (_, i) => (
          <line key={i} x1={2 + (i + 1) * pw} x2={2 + (i + 1) * pw} y1={2} y2={h + 2} className="stroke-ink-soft" strokeWidth={pieces > 20 ? 0.6 : 1} />
        ))}
      <rect x={2} y={2} width={width} height={h} rx={4} fill="none" className="stroke-ink" strokeWidth={1.5} />
    </svg>
  );
}

function Row({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="flex items-center gap-3">
      <div className="w-14 shrink-0 text-right text-[17px]">
        <MathText text={`$${label}$`} inline />
      </div>
      <div className="flex-1 space-y-1">{children}</div>
    </div>
  );
}

type Run = { n: number; className: string; hatch?: boolean };

/** Bars for a count of pieces that may run past one whole. */
function Wholes({ pieces, runs }: { pieces: number; runs: Run[] }) {
  const bars: Run[][] = [[]];
  let room = pieces;
  for (const r of runs) {
    let left = r.n;
    while (left > 0) {
      if (room === 0) {
        bars.push([]);
        room = pieces;
      }
      const take = Math.min(room, left);
      bars[bars.length - 1]?.push({ ...r, n: take });
      left -= take;
      room -= take;
    }
  }
  return (
    <>
      {bars.map((these, b) => (
        <Bar key={b} pieces={pieces} runs={these} />
      ))}
    </>
  );
}

function FractionBars({ p, frame }: { p: Kind<"fractionBars">; frame: number }) {
  const { a, b, op } = p;
  if (op === "*") return <AreaModel a={a} b={b} frame={frame} />;
  const { L, an, bn } = common(a, b);
  const recut = frame >= 1;
  const A = recut ? { pieces: L, n: an } : { pieces: a[1], n: a[0] };
  const B = recut ? { pieces: L, n: bn } : { pieces: b[1], n: b[0] };
  const label = (n: number, d: number) => (recut ? `\\tfrac{${n}}{${d}}` : `\\tfrac{${n}}{${d}}`);
  const aCls = "fill-accent/70";
  const bCls = "fill-good/70";
  return (
    <div className="space-y-2" role="img" aria-label="Fraction bars">
      <Row label={label(A.n, A.pieces)}>
        <Wholes pieces={A.pieces} runs={[{ n: A.n, className: aCls }]} />
      </Row>
      <Row label={label(B.n, B.pieces)}>
        <Wholes pieces={B.pieces} runs={[{ n: B.n, className: bCls }]} />
      </Row>
      {frame >= 2 && op !== "/" && (
        <motion.div initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} className="border-t border-grid pt-2">
          <Row label={fracTex(op === "+" ? an + bn : an - bn, L)}>
            <Wholes
              pieces={L}
              runs={op === "+" ? [{ n: an, className: aCls }, { n: bn, className: bCls }] : [{ n: an - bn, className: aCls }, { n: bn, className: "", hatch: true }]}
            />
          </Row>
        </motion.div>
      )}
      {frame >= 2 && op === "/" && (
        <motion.div initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} className="border-t border-grid pt-2">
          <Row label={fracTex(an, bn)}>
            <Wholes
              pieces={L}
              runs={Array.from({ length: Math.ceil(an / bn) }, (_, i) => ({
                n: Math.min(bn, an - i * bn),
                className: i % 2 ? "fill-good/70" : "fill-accent/70",
              }))}
            />
            <p className="text-[13px] text-ink-soft">Each colour is one group of {bn} piece{bn > 1 ? "s" : ""}.</p>
          </Row>
        </motion.div>
      )}
    </div>
  );
}

function AreaModel({ a, b, frame }: { a: [number, number]; b: [number, number]; frame: number }) {
  const S = 168;
  const cw = S / a[1];
  const rh = S / b[1];
  return (
    <div className="flex items-center justify-center gap-4" role="img" aria-label="Area model">
      <svg viewBox={`0 0 ${S + 4} ${S + 4}`} className="block w-[172px]">
        <motion.rect x={2} y={2} width={cw * a[0]} height={S} className="fill-accent/25" initial={{ opacity: 0 }} animate={{ opacity: 1 }} />
        {frame >= 1 && <motion.rect x={2} y={2 + S - rh * b[0]} width={S} height={rh * b[0]} className="fill-good/25" initial={{ opacity: 0 }} animate={{ opacity: 1 }} />}
        {frame >= 2 && (
          <motion.rect x={2} y={2 + S - rh * b[0]} width={cw * a[0]} height={rh * b[0]} className="fill-accent" initial={{ opacity: 0 }} animate={{ opacity: 0.85 }} />
        )}
        {Array.from({ length: a[1] - 1 }, (_, i) => (
          <line key={`c${i}`} x1={2 + (i + 1) * cw} x2={2 + (i + 1) * cw} y1={2} y2={S + 2} className="stroke-ink-soft" strokeWidth={1} />
        ))}
        {frame >= 1 &&
          Array.from({ length: b[1] - 1 }, (_, i) => (
            <line key={`r${i}`} x1={2} x2={S + 2} y1={2 + (i + 1) * rh} y2={2 + (i + 1) * rh} className="stroke-ink-soft" strokeWidth={1} />
          ))}
        <rect x={2} y={2} width={S} height={S} rx={4} fill="none" className="stroke-ink" strokeWidth={1.5} />
      </svg>
      <div className="space-y-1 text-[16px]">
        <div className="text-accent"><MathText text={`$${fracTex(...a)}$ across`} inline /></div>
        {frame >= 1 && <div className="text-good"><MathText text={`$${fracTex(...b)}$ up`} inline /></div>}
        {frame >= 2 && <div className="font-semibold"><MathText text={`overlap $${fracTex(a[0] * b[0], a[1] * b[1])}$`} inline /></div>}
      </div>
    </div>
  );
}

// ---------- percents ----------

function PercentBar({ p, frame }: { p: Kind<"percentBar">; frame: number }) {
  const x0 = 20;
  const bw = W - 40;
  const y = 34;
  const h = 30;
  const topLabels: { at: number; text: string; strong?: boolean }[] = [];
  const bottomLabels: { at: number; text: string; strong?: boolean }[] = [];
  const shapes: React.ReactNode[] = [];
  let pieces = 0;

  if (p.mode === "toPercent") {
    pieces = p.d;
    const pw = bw / p.d;
    shapes.push(<rect key="s" x={x0} y={y} width={pw * p.n} height={h} className="fill-accent/70" />);
    if (frame >= 1) shapes.push(<rect key="u" x={x0} y={y} width={pw} height={h} className="fill-accent" />);
    topLabels.push({ at: 0, text: "0%" }, { at: 1, text: "100%" });
    if (frame >= 1) bottomLabels.push({ at: 0.5 / p.d, text: `${fmt(100 / p.d)}%` });
    bottomLabels.push({ at: p.n / p.d, text: frame >= 2 ? `${fmt((p.n / p.d) * 100)}%` : "?", strong: true });
  } else {
    const scale = p.mode === "up" ? 100 + p.pct : 100; // percent at the right edge
    const at = (pct: number) => pct / scale;
    const base = fmt(p.base);
    const part = fmt((p.pct / 100) * p.base);
    if (p.mode === "of") {
      shapes.push(<rect key="s" x={x0} y={y} width={bw * at(p.pct)} height={h} className="fill-accent/70" />);
      if (frame === 1) shapes.push(<rect key="u" x={x0} y={y} width={Math.max(2, bw / 100)} height={h} className="fill-ink" />);
      topLabels.push({ at: 1, text: "100%" }, { at: at(p.pct), text: `${p.pct}%`, strong: true });
      bottomLabels.push({ at: 1, text: base });
      if (frame === 1) bottomLabels.push({ at: 0.01, text: `1% = ${fmt(p.base / 100)}` });
      bottomLabels.push({ at: at(p.pct), text: frame >= 2 ? fmt((p.pct / 100) * p.base) : "?", strong: true });
    } else if (p.mode === "off") {
      const keep = 100 - p.pct;
      shapes.push(<rect key="k" x={x0} y={y} width={bw * at(keep)} height={h} className="fill-accent/70" />);
      shapes.push(<rect key="o" x={x0 + bw * at(keep)} y={y} width={bw * at(p.pct)} height={h} fill="url(#phatch)" opacity={frame >= 1 ? 0.8 : 0.35} />);
      topLabels.push({ at: at(keep), text: `${keep}%` }, { at: 1, text: "100%" });
      bottomLabels.push({ at: 1, text: base });
      if (frame >= 1) topLabels.push({ at: at(keep + p.pct / 2), text: `−${p.pct}%` });
      if (frame >= 1) bottomLabels.push({ at: at(keep + p.pct / 2), text: `−${part}` });
      bottomLabels.push({ at: at(keep), text: frame >= 2 ? fmt(p.base - (p.pct / 100) * p.base) : "?", strong: true });
    } else {
      shapes.push(<rect key="b" x={x0} y={y} width={bw * at(100)} height={h} className="fill-accent/70" />);
      shapes.push(<rect key="e" x={x0 + bw * at(100)} y={y} width={bw * at(p.pct)} height={h} className={frame >= 1 ? "fill-good" : "fill-good/40"} />);
      topLabels.push({ at: at(100), text: "100%" }, { at: 1, text: `${100 + p.pct}%` });
      bottomLabels.push({ at: at(100), text: base });
      if (frame >= 1) bottomLabels.push({ at: at(100 + p.pct / 2), text: `+${part}` });
      bottomLabels.push({ at: 1, text: frame >= 2 ? fmt(p.base + (p.pct / 100) * p.base) : "?", strong: true });
    }
  }

  const label = (l: { at: number; text: string; strong?: boolean }, ly: number, key: string) => {
    const lx = x0 + bw * l.at;
    const anchor = l.at >= 0.92 ? "end" : l.at <= 0.06 ? "start" : "middle";
    return (
      <text key={key} x={lx} y={ly} textAnchor={anchor} className={`text-[12px] ${l.strong ? "fill-accent font-bold" : "fill-ink-soft"}`}>
        {l.text}
      </text>
    );
  };

  return (
    <svg viewBox={`0 0 ${W} 92`} className="block w-full" role="img" aria-label="Percent bar">
      <defs>
        <pattern id="phatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="6" className="stroke-miss" strokeWidth="2" />
        </pattern>
      </defs>
      {shapes}
      {pieces > 1 &&
        pieces <= 40 &&
        Array.from({ length: pieces - 1 }, (_, i) => (
          <line key={i} x1={x0 + ((i + 1) * bw) / pieces} x2={x0 + ((i + 1) * bw) / pieces} y1={y} y2={y + h} className="stroke-ink-soft" strokeWidth={1} />
        ))}
      <rect x={x0} y={y} width={bw} height={h} rx={4} fill="none" className="stroke-ink" strokeWidth={1.5} />
      {topLabels.map((l, i) => label(l, y - 8, `t${i}`))}
      {bottomLabels.map((l, i) => label(l, y + h + 18, `b${i}`))}
    </svg>
  );
}
