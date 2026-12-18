import type { Step } from "../content/types";
import type { StepGrader } from "./types";

/** Response: choice indices in the order the learner arranged them. */
export type OrderResponse = number[];

export function correctOrder(step: Step): number[] {
  return step.answer.value.split(",").map((s) => Number(s.trim()));
}

/** Starting order: the choices as written, unless that is already the answer (then rotated). */
export function initialOrder(step: Step): number[] {
  const n = step.choices?.length ?? 0;
  const base = Array.from({ length: n }, (_, i) => i);
  const key = correctOrder(step);
  const same = base.every((v, i) => v === key[i]);
  return same && n > 1 ? [...base.slice(1), base[0]!] : base;
}

export const orderGrader: StepGrader<OrderResponse> = {
  canCheck(step, response) {
    return !!response && response.length === (step.choices?.length ?? 0);
  },
  grade(step, response) {
    const key = correctOrder(step);
    const inPlace = response.filter((v, i) => v === key[i]).length;
    if (inPlace === key.length) return { correct: true, feedback: step.feedback.correct, specific: false };
    const where = `${inPlace} of ${key.length} are in the right place.`;
    return { correct: false, feedback: `${step.feedback.incorrect} ${where}`.trim(), specific: false };
  },
};
