import { motion } from "framer-motion";
import { useEffect, useRef, useState } from "react";
import type { Step } from "../content/types";
import { askSmartHint, describeAnswer, hintKey, SMART_HINT_MESSAGES } from "../lib/smartHint";
import { MathText } from "./MathText";

const MAX = 3;

/** One more hint, written for the learner's own answer. Offered once the built-in hints run out. */
export function SmartHint({ step, value, level, locked, onUsed }: { step: Step; value: unknown; level: number; locked: boolean; onUsed: () => void }) {
  const [hints, setHints] = useState<{ key: string; text: string; answered: boolean }[]>([]);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const asking = useRef(false);
  const newest = useRef<HTMLDivElement>(null);
  const answer = describeAnswer(step, value);
  const key = hintKey(step.id, answer);
  const canAsk = !locked && hints.length < MAX && !hints.some((h) => h.key === key);

  useEffect(() => {
    if (hints.length > 0) newest.current?.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }, [hints.length]);

  async function ask() {
    if (asking.current) return;
    asking.current = true;
    setBusy(true);
    setMessage(null);
    const r = await askSmartHint(step, value, level);
    asking.current = false;
    setBusy(false);
    if (r.ok) {
      setHints((h) => [...h, { key, text: r.hint, answered: answer !== "" }]);
      onUsed();
    } else setMessage(SMART_HINT_MESSAGES[r.reason]);
  }

  return (
    <>
      {hints.map((h, i) => (
        <motion.div
          ref={i === hints.length - 1 ? newest : undefined}
          key={h.key}
          initial={{ opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          data-testid="smart-hint-text"
          className="scroll-mb-4 rounded-2xl bg-accent/10 px-4 py-3 text-[16px] ring-1 ring-accent/40"
        >
          <p className="mb-1 text-[13px] font-semibold text-ink-soft">{h.answered ? "About your answer" : "One more nudge"}</p>
          <MathText text={h.text} />
        </motion.div>
      ))}
      {canAsk && (
        <button
          type="button"
          data-testid="smart-hint"
          onClick={() => void ask()}
          aria-busy={busy}
          className="min-h-[44px] rounded-full px-4 font-round text-[16px] font-semibold text-accent"
        >
          {busy ? "Thinking…" : "Ask for a smarter hint"}
        </button>
      )}
      <p role="status" data-testid="smart-hint-status" className={message && !locked ? "px-4 text-[15px] text-ink-soft" : "sr-only"}>
        {message && !locked ? message : ""}
      </p>
    </>
  );
}
