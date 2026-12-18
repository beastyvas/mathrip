import type { GradeResult } from "../graders";
import type { Step } from "../content/types";
import { ChoiceStep } from "./ChoiceStep";
import { ExplainerStep } from "./ExplainerStep";
import { NumericStep } from "./NumericStep";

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
    default:
      return <p className="text-ink-soft">This step type arrives in a later update.</p>;
  }
}
