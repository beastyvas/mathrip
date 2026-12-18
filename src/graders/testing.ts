import type { Step } from "../content/types";

export function makeStep(over: Partial<Step>): Step {
  return {
    id: "t-s01",
    type: "numericInput",
    prompt: "",
    choices: null,
    answer: { kind: "number", value: "0", tolerance: null, sympy: null },
    commonWrongAnswers: null,
    feedback: { correct: "yes", incorrect: "generic no" },
    hints: [],
    explanation: "",
    widget: null,
    ...over,
  };
}
