import type { GradeResult } from "../graders";
import type { Step } from "../content/types";
import { ChoiceStep } from "./ChoiceStep";
import { ExplainerStep } from "./ExplainerStep";
import { ExpressionStep } from "./ExpressionStep";
import { NumericStep } from "./NumericStep";
import { OrderStep } from "./OrderStep";

/** Which on-screen keypad a step needs, if any. */
export function keypadFor(step: Step): "numeric" | "expression" | null {
  if (step.type === "numericInput") return "numeric";
  if (step.type === "expressionInput") return "expression";
  return null;
}

export function StepView({
  step,
  value,
  onChange,
  result,
}: {
  step: Step;
  value: unknown;
  onChange: (v: unknown) => void;
  result: GradeResult | null;
}) {
  switch (step.type) {
    case "explainer":
      return <ExplainerStep step={step} />;
    case "multipleChoice":
    case "trueFalse":
      return <ChoiceStep step={step} value={value as number[] | null} onChange={onChange} result={result} />;
    case "numericInput":
      return <NumericStep step={step} value={value as string | null} onChange={onChange} result={result} />;
    case "expressionInput":
      return <ExpressionStep step={step} value={value as string | null} onChange={onChange} result={result} />;
    case "orderSteps":
      return <OrderStep step={step} value={value as number[] | null} onChange={onChange} result={result} />;
    default:
      return <p className="text-ink-soft">This step type arrives in a later update.</p>;
  }
}
