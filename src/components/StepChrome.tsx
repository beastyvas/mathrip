import { AnimatePresence, motion } from "framer-motion";
import type { GradeResult } from "../graders";
import type { Step, Visual } from "../content/types";
import { Walkthrough } from "../visuals/Visual";
import { MathText } from "./MathText";
import { SmartHint } from "./SmartHint";

/** Hints revealed one at a time, with a button for the next one. */
export function Hints({ step, value, shown, onMore, locked }: { step: Step; value: unknown; shown: number; onMore: () => void; locked: boolean }) {
  const hints = step.hints;
  return (
    <div className="mt-5 space-y-2">
      {hints.slice(0, shown).map((h, i) => (
        <motion.div key={i} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} className="rounded-2xl bg-accent/10 px-4 py-3 text-[16px]">
          <MathText text={h} />
        </motion.div>
      ))}
      {shown < hints.length && !locked && (
        <button
          type="button"
          data-testid="hint"
          onClick={onMore}
          className="min-h-[44px] rounded-full px-4 font-round text-[16px] font-semibold text-accent"
        >
          {shown === 0 ? "Hint" : "Another hint"}
        </button>
      )}
      {shown >= hints.length && <SmartHint step={step} value={value} level={shown + 1} locked={locked} onUsed={onMore} />}
    </div>
  );
}

/** The sheet that slides up after Check: verdict, specific feedback, and the "Why?" explanation. */
export function FeedbackSheet({
  result,
  title,
  explanation,
  showWhy,
  onWhy,
  note,
  visual,
}: {
  result: GradeResult | null;
  title: string;
  explanation: string;
  showWhy: boolean;
  onWhy: () => void;
  note?: string;
  /** Picture to step through above the explanation. */
  visual?: Visual | null;
}) {
  return (
    <AnimatePresence>
      {result && (
        <motion.section
          key="sheet"
          role="status"
          aria-live="polite"
          data-testid="feedback"
          data-correct={result.correct}
          initial={{ y: "100%" }}
          animate={{ y: 0 }}
          exit={{ y: "100%" }}
          transition={{ type: "spring", stiffness: 420, damping: 38 }}
          className={`absolute inset-x-0 bottom-0 min-h-full rounded-t-3xl px-5 pt-5 pb-[calc(env(safe-area-inset-bottom)+92px)] shadow-[0_-8px_24px_rgba(15,20,36,0.08)] ${result.correct ? "bg-good-wash" : "bg-miss-wash"}`}
        >
          <div className="mx-auto max-w-xl">
            <h2 className={`font-round text-[22px] font-bold ${result.correct ? "text-good" : "text-miss"}`}>{title}</h2>
            {result.feedback && !isBareVerdict(result.feedback) && <MathText text={result.feedback} className="mt-1 text-[16px]" />}
            {showWhy ? (
              <div className={`mt-3 overflow-y-auto ${visual ? "max-h-[56dvh]" : "max-h-[30dvh]"} space-y-2`}>
                {visual && <Walkthrough visual={visual} />}
                <div className="rounded-2xl bg-sheet/70 p-3 text-[16px]" data-testid="explanation">
                  <MathText text={explanation} />
                </div>
              </div>
            ) : (
              explanation && (
                <button
                  type="button"
                  onClick={onWhy}
                  className="mt-2 min-h-[44px] font-round text-[16px] font-semibold text-ink-soft underline underline-offset-4"
                >
                  Why?
                </button>
              )
            )}
            {note && (
              <p className="mt-2 text-[15px] text-ink-soft" data-testid="feedback-note">
                {note}
              </p>
            )}
          </div>
        </motion.section>
      )}
    </AnimatePresence>
  );
}

/** "Correct!" under a "Correct" heading says nothing new. */
export function isBareVerdict(text: string): boolean {
  return /^(correct|right|yes|nice|great|exactly|not quite|incorrect|no)[.!]*$/i.test(text.trim());
}
