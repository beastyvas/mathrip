import type { Step } from "../content/types";

export interface GradeResult {
  correct: boolean;
  /** Feedback to show: a matched wrong path's text, else the step's generic feedback. */
  feedback: string;
  /** True when the response matched a commonWrongAnswer or a choice's own feedback. */
  specific: boolean;
}

/** One pure grader per interaction type. */
export interface StepGrader<R> {
  /** Whether the response is complete enough to check. */
  canCheck(step: Step, response: R | null): boolean;
  grade(step: Step, response: R): GradeResult;
}
