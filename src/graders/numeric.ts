import type { Step } from "../content/types";
import { latexToNumberText, numbersMatch, parseNumber as parsePlain } from "./numbers";

/** Accepts plain text ("-3/4") or what the math field produces ("-\\frac{3}{4}"). */
const parseNumber = (s: string) => parsePlain(latexToNumberText(s));
import type { StepGrader } from "./types";

export const numericGrader: StepGrader<string> = {
  canCheck(_step, response) {
    return !!response && parseNumber(response) !== null;
  },
  grade(step: Step, response: string) {
    const got = parseNumber(response);
    const key = parseNumber(step.answer.value);
    if (got === null || key === null) {
      return { correct: false, feedback: "Enter a number, like -3, 0.5 or 3/4.", specific: true };
    }
    if (numbersMatch(got, key, step.answer.tolerance)) {
      return { correct: true, feedback: step.feedback.correct, specific: false };
    }
    for (const w of step.commonWrongAnswers ?? []) {
      const wv = parseNumber(w.value);
      if (wv !== null && numbersMatch(got, wv, step.answer.tolerance)) {
        return { correct: false, feedback: w.feedback, specific: true };
      }
    }
    return { correct: false, feedback: step.feedback.incorrect, specific: false };
  },
};
