import type { Step } from "../content/types";
import { widgetParams } from "../content/widgets";
import { evaluate } from "./mathjson";
import { parseSympy, type MathJson } from "./sympyParse";
import type { StepGrader } from "./types";

/** Response: the slider values, by parameter name. */
export type SliderResponse = Record<string, number>;

/** "a=2, b=-1/2" -> { a: 2, b: -0.5 } */
export function parseAssignments(value: string): Record<string, number> {
  const out: Record<string, number> = {};
  for (const part of value.split(",")) {
    const [name, v] = part.split("=").map((s) => s.trim());
    if (!name || v === undefined) throw new Error(`Bad assignment ${part}`);
    const [n, d] = v.split("/");
    out[name] = Number(n) / (d === undefined ? 1 : Number(d));
  }
  return out;
}

export function initialSliders(step: Step): SliderResponse {
  return Object.fromEntries(widgetParams(step, "sliderExplore").sliders.map((s) => [s.name, s.start]));
}

/** f(x) with the sliders' current values plugged in. */
export function curve(f: MathJson, values: SliderResponse): (x: number) => number {
  return (x) => evaluate(f, { ...values, x });
}

export function parseCurve(step: Step): MathJson {
  return parseSympy(widgetParams(step, "sliderExplore").f);
}

export const sliderGrader: StepGrader<SliderResponse> = {
  canCheck(step, response) {
    if (!response) return false;
    return widgetParams(step, "sliderExplore").sliders.every((s) => typeof response[s.name] === "number");
  },
  grade(step, response) {
    const p = widgetParams(step, "sliderExplore");
    const key = parseAssignments(step.answer.value);
    const off = p.sliders.filter((s) => Math.abs((response[s.name] ?? NaN) - (key[s.name] ?? NaN)) > (step.answer.tolerance ?? s.step / 2));
    if (off.length === 0) return { correct: true, feedback: step.feedback.correct, specific: false };
    if (off.length < p.sliders.length) {
      const names = off.map((s) => `$${s.name}$`).join(" and ");
      return { correct: false, feedback: `Close: ${names} still ${off.length > 1 ? "need" : "needs"} adjusting.`, specific: true };
    }
    // Say how far the curve misses the first target, when there is one.
    const t = p.targets[0];
    if (t) {
      const y = curve(parseCurve(step), response)(t[0]);
      const dir = y > t[1] ? "above" : "below";
      return { correct: false, feedback: `At $x = ${t[0]}$ your curve is ${dir} the ring.`, specific: true };
    }
    return { correct: false, feedback: step.feedback.incorrect, specific: false };
  },
};

const fmt = (v: number) => String(Math.round(v * 100) / 100);

/**
 * The function's TeX with slider values filled in: "y = {a}x + {b}" with a = 2, b = -1
 * gives "y = 2x - 1". A {name} right before a letter or "(" is a coefficient (1 and -1 drop).
 */
export function fillTex(tex: string, vals: SliderResponse): string {
  let out = tex;
  for (const [name, v] of Object.entries(vals)) {
    const n = fmt(v);
    out = out
      .replace(new RegExp(`\\+\\s*\\{${name}\\}`, "g"), v < 0 ? `- ${fmt(-v)}` : `+ ${n}`)
      .replace(new RegExp(`\\{${name}\\}(?=[a-zA-Z(\\\\])`, "g"), v === 1 ? "" : v === -1 ? "-" : n)
      .replace(new RegExp(`\\{${name}\\}`, "g"), n);
  }
  return out.replace(/\+ 0(?![\d.])/g, "").replace(/\s+/g, " ").trim();
}
