import type { Step } from "../content/types";
import { widgetParams } from "../content/widgets";
import type { StepGrader } from "./types";

/** matchPairs response: for each left item, the index of the right item paired with it (-1 = none). */
export type MatchResponse = number[];

/** fillBlanks response: for each blank, the index of the token in it (-1 = empty). */
export type BlanksResponse = number[];

const indices = (value: string) => value.split(",").map((s) => Number(s.trim()));

export function blankCount(step: Step): number {
  return widgetParams(step, "fillBlanks").template.split("[]").length - 1;
}

export const matchGrader: StepGrader<MatchResponse> = {
  canCheck(step, response) {
    const n = widgetParams(step, "matchPairs").left.length;
    return !!response && response.length === n && response.every((r) => r >= 0);
  },
  grade(step, response) {
    const key = indices(step.answer.value);
    const right = response.filter((r, i) => r === key[i]).length;
    if (right === key.length) return { correct: true, feedback: step.feedback.correct, specific: false };
    return { correct: false, feedback: `${step.feedback.incorrect} ${right} of ${key.length} pairs match.`.trim(), specific: false };
  },
};

export const blanksGrader: StepGrader<BlanksResponse> = {
  canCheck(step, response) {
    return !!response && response.length === blankCount(step) && response.every((r) => r >= 0);
  },
  grade(step, response) {
    const { tokens } = widgetParams(step, "fillBlanks");
    // Compare token text, so two identical tokens are interchangeable.
    const key = indices(step.answer.value).map((i) => tokens[i]);
    const got = response.map((i) => tokens[i]);
    const right = got.filter((t, i) => t === key[i]).length;
    if (right === key.length) return { correct: true, feedback: step.feedback.correct, specific: false };
    if (key.length > 1) {
      return { correct: false, feedback: `${step.feedback.incorrect} ${right} of ${key.length} blanks are right.`.trim(), specific: false };
    }
    return { correct: false, feedback: step.feedback.incorrect, specific: false };
  },
};
