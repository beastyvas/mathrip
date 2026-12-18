import type { Step } from "../content/types";
import type { StepGrader } from "./types";

/** Response: selected choice indices. Single-select steps use a one-element array. */
export type ChoiceResponse = number[];

export function correctIndices(step: Step): number[] {
  return (step.choices ?? []).flatMap((c, i) => (c.isCorrect ? [i] : []));
}

export function isMultiSelect(step: Step): boolean {
  return correctIndices(step).length > 1;
}

export const choiceGrader: StepGrader<ChoiceResponse> = {
  canCheck(_step, response) {
    return !!response && response.length > 0;
  },
  grade(step, response) {
    const want = [...correctIndices(step)].sort();
    const got = [...new Set(response)].sort();
    const correct = want.length === got.length && want.every((v, i) => v === got[i]);
    if (correct) return { correct, feedback: step.feedback.correct, specific: false };
    // Single-select: the picked choice's own feedback is the specific wrong path.
    const picked = got.length === 1 ? step.choices?.[got[0]!] : undefined;
    const own = picked && !picked.isCorrect ? picked.feedback.trim() : "";
    return own
      ? { correct, feedback: own, specific: true }
      : { correct, feedback: step.feedback.incorrect, specific: false };
  },
};
