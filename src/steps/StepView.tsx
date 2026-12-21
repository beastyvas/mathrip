import type { GradeResult } from "../graders";
import type { Step } from "../content/types";
import { ChoiceStep } from "./ChoiceStep";
import { ExplainerStep } from "./ExplainerStep";
import { ExpressionStep } from "./ExpressionStep";
import { NumericStep } from "./NumericStep";
import { BlanksStep, MatchStep, NumberLineStep } from "./InteractiveSteps";
import { OrderStep } from "./OrderStep";
import { lazy, Suspense } from "react";
import type { GraphPlotResponse } from "../graders/graphPlot";
import type { SliderResponse } from "../graders/slider";
import type { NumberLineResponse } from "../graders/numberLine";

// Mafs ships in its own chunk, loaded when a graph step first appears.
const GraphPlotStep = lazy(() => import("./GraphSteps").then((m) => ({ default: m.GraphPlotStep })));
const SliderStep = lazy(() => import("./GraphSteps").then((m) => ({ default: m.SliderStep })));
const graphFallback = <div className="h-[360px]" />;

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
    case "graphPlot":
      return (
        <Suspense fallback={graphFallback}>
          <GraphPlotStep step={step} value={value as GraphPlotResponse | null} onChange={onChange} result={result} />
        </Suspense>
      );
    case "sliderExplore":
      return (
        <Suspense fallback={graphFallback}>
          <SliderStep step={step} value={value as SliderResponse | null} onChange={onChange} result={result} />
        </Suspense>
      );
    case "numberLine":
      return <NumberLineStep step={step} value={value as NumberLineResponse | null} onChange={onChange} result={result} />;
    case "matchPairs":
      return <MatchStep step={step} value={value as number[] | null} onChange={onChange} result={result} />;
    case "fillBlanks":
      return <BlanksStep step={step} value={value as number[] | null} onChange={onChange} result={result} />;
    default:
      return <p className="text-ink-soft">This step type arrives in a later update.</p>;
  }
}
