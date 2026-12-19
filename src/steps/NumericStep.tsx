import { MathInput } from "../components/MathInput";
import { MathText } from "../components/MathText";
import type { StepProps } from "./types";
import { showsInQuestion } from "../visuals/frames";
import { QuestionVisual } from "../visuals/Visual";

/** Number entry through the math field and the numeric keypad (rendered by the player). */
export function NumericStep({ step, value, onChange, result }: StepProps<string>) {
  return <AnswerField step={step} value={value} onChange={onChange} result={result} testId="numeric-input" />;
}

export function AnswerField({ step, value, onChange, result, testId }: StepProps<string> & { testId: string }) {
  const ring = result ? (result.correct ? "ring-2 ring-good" : "ring-2 ring-miss") : "ring-1 ring-grid focus-within:ring-2 focus-within:ring-accent";
  return (
    <div className="space-y-5">
      <MathText text={step.prompt} className="text-[19px] leading-relaxed" />
      {step.visual && showsInQuestion(step.visual) && <QuestionVisual visual={step.visual} />}
      <div className={`flex min-h-[60px] items-center rounded-2xl bg-sheet px-2 py-1 transition-shadow ${ring}`}>
        <MathInput value={value ?? ""} onChange={onChange} locked={result !== null} label="Your answer" testId={testId} />
      </div>
    </div>
  );
}
