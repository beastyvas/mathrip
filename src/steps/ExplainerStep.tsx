import { MathText } from "../components/MathText";
import type { Step } from "../content/types";

export function ExplainerStep({ step }: { step: Step }) {
  return (
    <div className="rounded-3xl bg-sheet p-5 ring-1 ring-grid">
      <MathText text={step.prompt} className="text-[18px] leading-relaxed" />
    </div>
  );
}
