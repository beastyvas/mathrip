import { motion } from "framer-motion";
import { useEffect, useRef, useState } from "react";
import { MathText } from "../components/MathText";
import { widgetParams } from "../content/widgets";
import { blankCount, type BlanksResponse, type MatchResponse } from "../graders/match";
import { initialNumberLine, type NumberLineResponse } from "../graders/numberLine";
import { sounds } from "../lib/sound";
import type { StepProps } from "./types";

const fmt = (v: number) => String(Math.round(v * 100) / 100);

function Segmented<T extends string>({
  options,
  value,
  onChange,
  disabled,
  testid,
}: {
  options: { value: T; label: React.ReactNode; aria: string }[];
  value: T;
  onChange: (v: T) => void;
  disabled: boolean;
  testid: string;
}) {
  return (
    <div className="inline-flex rounded-full bg-paper p-1 ring-1 ring-grid" role="radiogroup">
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          role="radio"
          aria-checked={value === o.value}
          aria-label={o.aria}
          disabled={disabled}
          data-testid={`${testid}-${o.value}`}
          onClick={() => {
            sounds.tap();
            onChange(o.value);
          }}
          className={`min-h-[40px] min-w-[64px] rounded-full px-3 font-round text-[15px] font-semibold ${value === o.value ? "bg-accent text-accent-ink" : "text-ink-soft"}`}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}

// ---------- numberLine ----------

const W = 340;
const PAD = 22;
const Y = 46;

export function NumberLineStep({ step, value, onChange, result }: StepProps<NumberLineResponse>) {
  const p = widgetParams(step, "numberLine");
  const v = value ?? initialNumberLine(step);
  const locked = result !== null;
  const svg = useRef<SVGSVGElement>(null);
  const [drag, setDrag] = useState<number | null>(null);

  useEffect(() => {
    if (value === null) onChange(initialNumberLine(step));
  }, [value, step, onChange]);

  const sx = (n: number) => PAD + ((n - p.min) / (p.max - p.min)) * (W - 2 * PAD);
  const count = Math.round((p.max - p.min) / p.step);
  const every = count > 24 ? 5 : count > 12 ? 2 : 1;
  const ticks = Array.from({ length: count + 1 }, (_, i) => p.min + i * p.step);

  function at(clientX: number): number {
    const r = svg.current!.getBoundingClientRect();
    const raw = p.min + (((clientX - r.left) / r.width) * W - PAD) / (W - 2 * PAD) * (p.max - p.min);
    return Math.min(p.max, Math.max(p.min, Math.round(raw / p.step) * p.step));
  }

  function moveTo(i: number, clientX: number) {
    const n = at(clientX);
    if (n === v.points[i]?.at || v.points.some((q, j) => j !== i && q.at === n)) return;
    sounds.tap();
    onChange({ ...v, points: v.points.map((q, j) => (j === i ? { ...q, at: n } : q)) });
  }

  const color = result ? (result.correct ? "var(--color-good)" : "var(--color-miss)") : "var(--color-accent)";
  const xs = v.points.map((q) => sx(q.at)).sort((a, b) => a - b);
  const [a, b] = v.points.length === 2 ? [xs[0]!, xs[1]!] : v.dir === "right" ? [xs[0]!, W - 6] : [6, xs[0]!];
  const arrowRight = v.points.length === 1 && v.dir === "right";
  const arrowLeft = v.points.length === 1 && v.dir === "left";

  return (
    <div className="space-y-4">
      <MathText text={step.prompt} className="text-[19px] leading-relaxed" />
      <p className="text-[15px] text-ink-soft">Drag the {p.markers === 2 ? "dots" : "dot"}, then set {p.markers === 2 ? "each one" : "it"} open or closed{p.markers === 1 ? " and pick a direction" : ""}.</p>
      <div className="rounded-2xl bg-sheet px-1 py-3 ring-1 ring-grid">
        <svg
          ref={svg}
          viewBox={`0 0 ${W} 80`}
          className="block w-full touch-none select-none"
          data-testid="number-line-input"
          onPointerMove={(e) => drag !== null && !locked && moveTo(drag, e.clientX)}
          onPointerUp={() => setDrag(null)}
          onPointerCancel={() => setDrag(null)}
          onPointerDown={(e) => {
            // A tap on the line moves the nearest dot there.
            if (locked || drag !== null) return;
            const n = at(e.clientX);
            let near = 0;
            v.points.forEach((q, i) => {
              if (Math.abs(q.at - n) < Math.abs(v.points[near]!.at - n)) near = i;
            });
            setDrag(near);
            svg.current?.setPointerCapture(e.pointerId);
            moveTo(near, e.clientX);
          }}
        >
          <line x1={6} x2={W - 6} y1={Y} y2={Y} stroke="var(--color-ink-soft)" strokeWidth={2} />
          <path d={`M${W - 12} ${Y - 6} L${W - 4} ${Y} L${W - 12} ${Y + 6}`} fill="none" stroke="var(--color-ink-soft)" strokeWidth={2} />
          <path d={`M12 ${Y - 6} L4 ${Y} L12 ${Y + 6}`} fill="none" stroke="var(--color-ink-soft)" strokeWidth={2} />
          {ticks.map((t, i) => (
            <g key={t}>
              <line x1={sx(t)} x2={sx(t)} y1={Y - 6} y2={Y + 6} stroke="var(--color-ink-soft)" strokeWidth={1.5} />
              {i % every === 0 && (
                <text x={sx(t)} y={Y + 24} textAnchor="middle" fontSize={13} fill="var(--color-ink-soft)">
                  {fmt(t)}
                </text>
              )}
            </g>
          ))}
          <line x1={a} x2={b} y1={Y} y2={Y} stroke={color} strokeWidth={6} strokeLinecap="round" data-testid="number-line-shade" />
          {arrowRight && <path d={`M${W - 14} ${Y - 9} L${W - 2} ${Y} L${W - 14} ${Y + 9}`} fill={color} />}
          {arrowLeft && <path d={`M14 ${Y - 9} L2 ${Y} L14 ${Y + 9}`} fill={color} />}
          {v.points.map((q, i) => (
            <g key={i} data-testid={`nl-marker-${i}`} data-at={q.at}>
              <circle cx={sx(q.at)} cy={Y} r={22} fill="transparent" />
              <circle cx={sx(q.at)} cy={Y} r={9} fill={q.closed ? color : "var(--color-sheet)"} stroke={color} strokeWidth={3} />
              <text x={sx(q.at)} y={Y - 18} textAnchor="middle" fontSize={14} fontWeight={600} fill="var(--color-ink)">
                {fmt(q.at)}
              </text>
            </g>
          ))}
        </svg>
      </div>
      <div className="flex flex-wrap items-center gap-3">
        {[...v.points.keys()].map((i) => (
          <Segmented
            key={i}
            testid={`nl-fill-${i}`}
            disabled={locked}
            value={v.points[i]!.closed ? "closed" : "open"}
            onChange={(f) => onChange({ ...v, points: v.points.map((q, j) => (j === i ? { ...q, closed: f === "closed" } : q)) })}
            options={[
              { value: "open", label: v.points.length === 2 ? `${fmt(v.points[i]!.at)} ○` : "Open ○", aria: `Open dot at ${v.points[i]!.at}` },
              { value: "closed", label: v.points.length === 2 ? `${fmt(v.points[i]!.at)} ●` : "Closed ●", aria: `Closed dot at ${v.points[i]!.at}` },
            ]}
          />
        ))}
        {v.points.length === 1 && (
          <Segmented
            testid="nl-dir"
            disabled={locked}
            value={v.dir}
            onChange={(d) => onChange({ ...v, dir: d })}
            options={[
              { value: "left", label: "← Left", aria: "Shade left" },
              { value: "right", label: "Right →", aria: "Shade right" },
            ]}
          />
        )}
      </div>
    </div>
  );
}

// ---------- matchPairs ----------

export function MatchStep({ step, value, onChange, result }: StepProps<MatchResponse>) {
  const p = widgetParams(step, "matchPairs");
  const pairs = value ?? p.left.map(() => -1);
  const [sel, setSel] = useState<number | null>(null);
  const locked = result !== null;
  const key = step.answer.value.split(",").map(Number);

  function tapLeft(i: number) {
    if (locked) return;
    sounds.tap();
    if (pairs[i]! >= 0) onChange(pairs.map((r, j) => (j === i ? -1 : r)));
    setSel(sel === i ? null : i);
  }
  function tapRight(r: number) {
    if (locked) return;
    sounds.tap();
    const owner = pairs.indexOf(r);
    if (sel === null) {
      // Tapping a paired right item unpairs it.
      if (owner >= 0) onChange(pairs.map((x, j) => (j === owner ? -1 : x)));
      return;
    }
    const next = pairs.map((x, j) => (j === sel ? r : x === r ? -1 : x));
    onChange(next);
    setSel(null);
  }

  const ring = (paired: boolean, ok: boolean | null, active: boolean) =>
    ok === true ? "ring-2 ring-good bg-good-wash" : ok === false ? "ring-2 ring-miss bg-miss-wash" : active ? "ring-2 ring-accent bg-sheet" : paired ? "ring-1 ring-accent/60 bg-accent/5" : "ring-1 ring-grid bg-sheet";

  return (
    <div className="space-y-4">
      <MathText text={step.prompt} className="text-[19px] leading-relaxed" />
      <p className="text-[15px] text-ink-soft">Tap one on the left, then its partner on the right.</p>
      <div className="grid grid-cols-2 gap-3">
        <div className="space-y-3">
          {p.left.map((t, i) => {
            const ok = result ? pairs[i] === key[i] : null;
            return (
              <motion.button
                key={i}
                type="button"
                whileTap={locked ? undefined : { scale: 0.97 }}
                data-testid={`match-left-${i}`}
                aria-pressed={sel === i}
                onClick={() => tapLeft(i)}
                className={`flex min-h-[56px] w-full items-center gap-1.5 rounded-2xl px-2.5 py-2 text-left text-[16px] ${ring(pairs[i]! >= 0, ok, sel === i)}`}
              >
                <Badge n={pairs[i]! >= 0 ? i + 1 : null} />
                <MathText text={t} inline className="min-w-0" />
              </motion.button>
            );
          })}
        </div>
        <div className="space-y-3">
          {p.right.map((t, r) => {
            const owner = pairs.indexOf(r);
            const ok = result && owner >= 0 ? key[owner] === r : null;
            return (
              <motion.button
                key={r}
                type="button"
                whileTap={locked ? undefined : { scale: 0.97 }}
                data-testid={`match-right-${r}`}
                onClick={() => tapRight(r)}
                className={`flex min-h-[56px] w-full items-center gap-1.5 rounded-2xl px-2.5 py-2 text-left text-[16px] ${ring(owner >= 0, ok, false)}`}
              >
                <Badge n={owner >= 0 ? owner + 1 : null} />
                <MathText text={t} inline className="min-w-0" />
              </motion.button>
            );
          })}
        </div>
      </div>
    </div>
  );
}

function Badge({ n }: { n: number | null }) {
  return (
    <span className={`grid h-6 w-6 shrink-0 place-items-center rounded-full font-round text-[13px] font-bold ${n ? "bg-accent text-accent-ink" : "ring-1 ring-grid"}`}>
      {n ?? ""}
    </span>
  );
}

// ---------- fillBlanks ----------

export function BlanksStep({ step, value, onChange, result }: StepProps<BlanksResponse>) {
  const p = widgetParams(step, "fillBlanks");
  const n = blankCount(step);
  const filled = value ?? Array.from({ length: n }, () => -1);
  const [sel, setSel] = useState(0);
  const locked = result !== null;
  const parts = p.template.split("[]");
  const keyText = step.answer.value.split(",").map((i) => p.tokens[Number(i)]);

  function place(t: number) {
    if (locked) return;
    sounds.tap();
    const slot = filled[sel]! < 0 ? sel : filled.findIndex((x) => x < 0);
    const at = slot >= 0 ? slot : sel;
    const next = filled.map((x, i) => (i === at ? t : x));
    onChange(next);
    const free = next.findIndex((x) => x < 0);
    setSel(free >= 0 ? free : at);
  }
  function tapSlot(i: number) {
    if (locked) return;
    sounds.tap();
    if (filled[i]! >= 0) onChange(filled.map((x, j) => (j === i ? -1 : x)));
    setSel(i);
  }

  return (
    <div className="space-y-5">
      <MathText text={step.prompt} className="text-[19px] leading-relaxed" />
      <div className="flex flex-wrap items-center gap-x-1.5 gap-y-3 rounded-2xl bg-sheet px-4 py-4 text-[20px] ring-1 ring-grid" data-testid="blanks-sentence">
        {parts.map((text, i) => (
          <span key={i} className="contents">
            {text.trim() && <MathText text={text.trim()} inline />}
            {i < n && (
              <button
                type="button"
                data-testid={`blank-${i}`}
                onClick={() => tapSlot(i)}
                className={`inline-grid min-h-[44px] min-w-[56px] place-items-center rounded-xl px-2 ${
                  result
                    ? p.tokens[filled[i]!] === keyText[i]
                      ? "bg-good-wash ring-2 ring-good"
                      : "bg-miss-wash ring-2 ring-miss"
                    : sel === i && !locked
                      ? "bg-accent/10 ring-2 ring-accent"
                      : "bg-paper ring-1 ring-grid"
                }`}
              >
                {filled[i]! >= 0 ? <MathText text={p.tokens[filled[i]!]!} inline /> : <span className="text-ink-soft">?</span>}
              </button>
            )}
          </span>
        ))}
      </div>
      <div className="flex flex-wrap gap-2.5" data-testid="blanks-tokens">
        {p.tokens.map((t, i) => {
          const used = filled.includes(i);
          return (
            <motion.button
              key={i}
              type="button"
              disabled={locked || used}
              whileTap={{ scale: 0.95 }}
              data-testid={`token-${i}`}
              onClick={() => place(i)}
              className={`min-h-[48px] min-w-[52px] rounded-xl bg-sheet px-3 text-[18px] ring-1 ring-grid ${used ? "opacity-30" : ""}`}
            >
              <MathText text={t} inline />
            </motion.button>
          );
        })}
      </div>
    </div>
  );
}
