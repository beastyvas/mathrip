import type { Step } from "../content/types";
import type { GradeResult } from "../graders";

export interface StepProps<R> {
  step: Step;
  value: R | null;
  onChange: (value: R) => void;
  /** Set once the current attempt has been checked; inputs lock while feedback shows. */
  result: GradeResult | null;
}
