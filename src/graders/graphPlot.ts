import type { Step } from "../content/types";
import { widgetParams } from "../content/widgets";
import { evaluate } from "./mathjson";
import { parseSympy } from "./sympyParse";
import type { StepGrader } from "./types";

/** Response: the points the learner placed, in placement order. */
export type GraphPlotResponse = [number, number][];

const EPS = 1e-9;

/** "(2, 5); (-1, 3)" -> [[2, 5], [-1, 3]] */
export function parsePoints(value: string): [number, number][] {
  return value
    .split(";")
    .map((s) => s.trim())
    .filter(Boolean)
    .map((s) => {
      const m = /^\(\s*(-?[\d.]+(?:\/\d+)?)\s*,\s*(-?[\d.]+(?:\/\d+)?)\s*\)$/.exec(s);
      if (!m) throw new Error(`Bad point ${s}`);
      return [frac(m[1]!), frac(m[2]!)];
    });
}

function frac(s: string): number {
  const [n, d] = s.split("/");
  return Number(n) / (d === undefined ? 1 : Number(d));
}

export function snapTo(v: number, snap: number): number {
  return Math.round(v / snap) * snap;
}

/** Slope and intercept of the line through two points, or null if vertical. */
export function lineThrough(a: [number, number], b: [number, number]): { m: number; b: number } | null {
  if (Math.abs(a[0] - b[0]) < EPS) return null;
  const m = (b[1] - a[1]) / (b[0] - a[0]);
  return { m, b: a[1] - m * a[0] };
}

/** The key line y = m x + b, read off the answer expression. */
export function keyLine(step: Step): { m: number; b: number } {
  const f = parseSympy(step.answer.value);
  const b = evaluate(f, { x: 0 });
  return { m: evaluate(f, { x: 1 }) - b, b };
}

const fmt = (v: number) => String(Math.round(v * 1000) / 1000);

export const graphPlotGrader: StepGrader<GraphPlotResponse> = {
  canCheck(step, response) {
    if (!response) return false;
    const p = widgetParams(step, "graphPlot");
    if (p.mode === "line") return response.length === 2 && lineThrough(response[0]!, response[1]!) !== null;
    return response.length === p.count;
  },
  grade(step, response) {
    const p = widgetParams(step, "graphPlot");
    const tol = step.answer.tolerance ?? EPS;
    if (p.mode === "line") {
      const key = keyLine(step);
      const got = lineThrough(response[0]!, response[1]!);
      if (!got) return { correct: false, feedback: "Those points make a vertical line. Move one across.", specific: true };
      const mOk = Math.abs(got.m - key.m) <= tol;
      const bOk = Math.abs(got.b - key.b) <= tol;
      if (mOk && bOk) return { correct: true, feedback: step.feedback.correct, specific: false };
      if (mOk) return { correct: false, feedback: `Right steepness, but your line crosses the $y$-axis at $${fmt(got.b)}$.`, specific: true };
      if (bOk) return { correct: false, feedback: `It crosses the $y$-axis in the right place. Now check the slope: yours is $${fmt(got.m)}$.`, specific: true };
      return { correct: false, feedback: step.feedback.incorrect, specific: false };
    }
    const key = parsePoints(step.answer.value);
    const left = [...key];
    let hits = 0;
    for (const [x, y] of response) {
      const i = left.findIndex((k) => Math.abs(k[0] - x) <= tol && Math.abs(k[1] - y) <= tol);
      if (i >= 0) {
        hits++;
        left.splice(i, 1);
      }
    }
    if (hits === key.length) return { correct: true, feedback: step.feedback.correct, specific: false };
    if (key.length === 1) {
      const [[x, y]] = response as [[number, number]];
      const [[kx, ky]] = key as [[number, number]];
      if (Math.abs(x - ky) <= tol && Math.abs(y - kx) <= tol && kx !== ky) {
        return { correct: false, feedback: "Swapped: across ($x$) comes first, then up ($y$).", specific: true };
      }
      return { correct: false, feedback: step.feedback.incorrect, specific: false };
    }
    return { correct: false, feedback: `${step.feedback.incorrect} ${hits} of ${key.length} points are right.`.trim(), specific: false };
  },
};
