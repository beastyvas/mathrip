import { motion } from "framer-motion";
import { MathText } from "../components/MathText";
import { isMultiSelect } from "../graders/choice";
import { sounds } from "../lib/sound";
import { showsInQuestion } from "../visuals/frames";
import { QuestionVisual } from "../visuals/Visual";
import type { StepProps } from "./types";

export function ChoiceStep({ step, value, onChange, result }: StepProps<number[]>) {
  const multi = isMultiSelect(step);
  const selected = new Set(value ?? []);
  const locked = result !== null;
  const isTF = step.type === "trueFalse";

  function toggle(i: number) {
    if (locked) return;
    sounds.tap();
    if (!multi) return onChange([i]);
    const next = new Set(selected);
    if (next.has(i)) next.delete(i);
    else next.add(i);
    onChange([...next].sort());
  }

  return (
    <div className="space-y-5">
      <MathText text={step.prompt} className="text-[19px] leading-relaxed" />
      {step.visual && showsInQuestion(step.visual) && <QuestionVisual visual={step.visual} />}
      {multi && <p className="text-[15px] text-ink-soft">Select all that apply.</p>}
      <div className={isTF ? "grid grid-cols-2 gap-3" : "space-y-3"} role={multi ? "group" : "radiogroup"}>
        {(step.choices ?? []).map((c, i) => {
          const on = selected.has(i);
          const tone =
            on && result
              ? result.correct
                ? "ring-2 ring-good bg-good-wash"
                : "ring-2 ring-miss bg-miss-wash"
              : on
                ? "ring-2 ring-accent bg-sheet"
                : "ring-1 ring-grid bg-sheet";
          return (
            <motion.button
              key={i}
              type="button"
              role={multi ? "checkbox" : "radio"}
              aria-checked={on}
              data-testid={`choice-${i}`}
              whileTap={locked ? undefined : { scale: 0.98 }}
              onClick={() => toggle(i)}
              className={`flex min-h-[56px] w-full items-center rounded-2xl px-4 py-3 text-left text-[17px] transition-[box-shadow,background-color] ${tone} ${isTF ? "justify-center font-round font-semibold" : ""}`}
            >
              <MathText text={c.text} inline />
            </motion.button>
          );
        })}
      </div>
    </div>
  );
}
