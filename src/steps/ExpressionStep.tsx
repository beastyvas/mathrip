import { AnswerField } from "./NumericStep";
import type { StepProps } from "./types";

/** Algebraic answers, graded for equivalence (and form, when the step asks for one). */
export function ExpressionStep(props: StepProps<string>) {
  return <AnswerField {...props} testId="expression-input" />;
}
