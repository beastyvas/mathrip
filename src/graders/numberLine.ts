import type { Step } from "../content/types";
import { widgetParams } from "../content/widgets";
import type { StepGrader } from "./types";

/** One or two endpoint markers; with one marker, which way the shading goes. */
export interface NumberLineResponse {
  points: { at: number; closed: boolean }[];
  dir: "left" | "right";
}

/** A solution set on the line: lo..hi, either end possibly unbounded. */
export interface Interval {
  lo: number;
  hi: number;
  loClosed: boolean;
  hiClosed: boolean;
}

const NUM = String.raw`(-?\d+(?:\.\d+)?(?:/\d+)?)`;
const OP = String.raw`(<=|>=|<|>)`;

function num(s: string): number {
  const [n, d] = s.split("/");
  return Number(n) / (d === undefined ? 1 : Number(d));
}

/** "x > 3", "x <= -1", "3 > x", "-2 < x <= 4" -> Interval. */
export function parseInequality(text: string, v = "x"): Interval {
  const t = text.replace(/\s+/g, "");
  const both = new RegExp(`^${NUM}(<=|<)${v}(<=|<)${NUM}$`).exec(t);
  if (both) return { lo: num(both[1]!), loClosed: both[2] === "<=", hi: num(both[4]!), hiClosed: both[3] === "<=" };
  let m = new RegExp(`^${v}${OP}${NUM}$`).exec(t);
  let op: string;
  let a: number;
  if (m) {
    op = m[1]!;
    a = num(m[2]!);
  } else {
    m = new RegExp(`^${NUM}${OP}${v}$`).exec(t);
    if (!m) throw new Error(`Can't read inequality ${text}`);
    a = num(m[1]!);
    op = { "<": ">", ">": "<", "<=": ">=", ">=": "<=" }[m[2]!]!; // 3 > x is x < 3
  }
  if (op === ">" || op === ">=") return { lo: a, loClosed: op === ">=", hi: Infinity, hiClosed: false };
  return { lo: -Infinity, loClosed: false, hi: a, hiClosed: op === "<=" };
}

export function responseInterval(r: NumberLineResponse): Interval {
  if (r.points.length === 2) {
    const [p, q] = [...r.points].sort((a, b) => a.at - b.at) as [NumberLineResponse["points"][0], NumberLineResponse["points"][0]];
    return { lo: p.at, loClosed: p.closed, hi: q.at, hiClosed: q.closed };
  }
  const p = r.points[0]!;
  return r.dir === "right"
    ? { lo: p.at, loClosed: p.closed, hi: Infinity, hiClosed: false }
    : { lo: -Infinity, loClosed: false, hi: p.at, hiClosed: p.closed };
}

/** Where the markers start: away from the answer, so the first picture is never already right. */
export function initialNumberLine(step: Step): NumberLineResponse {
  const p = widgetParams(step, "numberLine");
  const mid = Math.round((p.min + p.max) / 2 / p.step) * p.step;
  const key = parseInequality(step.answer.value, p.variable);
  const away = (v: number) => (Math.abs(v - mid) < 1e-9 ? mid + 2 * p.step : mid);
  if (p.markers === 2) {
    const a = Math.round((p.min + (p.max - p.min) / 4) / p.step) * p.step;
    const b = Math.round((p.max - (p.max - p.min) / 4) / p.step) * p.step;
    const same = Math.abs(a - key.lo) < 1e-9 && Math.abs(b - key.hi) < 1e-9;
    return { points: [{ at: a, closed: false }, { at: same ? b - p.step : b, closed: false }], dir: "right" };
  }
  const bound = Number.isFinite(key.lo) ? key.lo : key.hi;
  return { points: [{ at: away(bound), closed: false }], dir: "right" };
}

export const numberLineGrader: StepGrader<NumberLineResponse> = {
  canCheck(_step, response) {
    return !!response && response.points.length > 0;
  },
  grade(step, response) {
    const p = widgetParams(step, "numberLine");
    const key = parseInequality(step.answer.value, p.variable);
    const got = responseInterval(response);
    const same = (a: number, b: number) => (a === b ? true : Math.abs(a - b) < 1e-9);
    const placeOk = same(got.lo, key.lo) && same(got.hi, key.hi);
    const endsOk = (!Number.isFinite(key.lo) || got.loClosed === key.loClosed) && (!Number.isFinite(key.hi) || got.hiClosed === key.hiClosed);
    if (placeOk && endsOk) return { correct: true, feedback: step.feedback.correct, specific: false };
    if (placeOk) {
      return {
        correct: false,
        feedback: "Right place and direction. Now the dot: closed (filled) means the number itself counts, open means it doesn't.",
        specific: true,
      };
    }
    if (p.markers === 1) {
      const kb = Number.isFinite(key.lo) ? key.lo : key.hi;
      const gb = Number.isFinite(got.lo) ? got.lo : got.hi;
      if (same(kb, gb)) return { correct: false, feedback: "The dot is in the right spot, but the shading goes the other way.", specific: true };
    }
    return { correct: false, feedback: step.feedback.incorrect, specific: false };
  },
};
