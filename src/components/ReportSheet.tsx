import { motion } from "framer-motion";
import { useEffect, useRef, useState } from "react";
import { saveReport } from "../lib/progress";
import { MathText } from "./MathText";

export interface ReportTarget {
  stepId: string;
  skillId: string;
  where: "lesson" | "review" | "placement";
  prompt: string;
}

const QUICK = ["The answer looks wrong", "Confusing wording", "Typo", "Hint didn't help", "Picture is off"];

/**
 * Flag a problem with the current step. Saved on this device only, exported from Profile
 * so bad content can be fixed in the pipeline. The card drops from the top so the iPhone
 * keyboard never covers it.
 */
export function ReportSheet({ target, onClose }: { target: ReportTarget; onClose: (saved: boolean) => void }) {
  const [note, setNote] = useState("");
  const [saving, setSaving] = useState(false);
  const field = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  async function save() {
    if (!note.trim() || saving) return;
    setSaving(true);
    await saveReport({ ...target, note });
    onClose(true);
  }

  return (
    <motion.div className="fixed inset-0 z-50" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.15 }}>
      <button type="button" aria-label="Cancel report" className="absolute inset-0 bg-black/40" onClick={() => onClose(false)} />
      <motion.div
        role="dialog"
        aria-modal="true"
        aria-labelledby="report-title"
        data-testid="report-sheet"
        className="safe-top absolute inset-x-0 top-0 mx-auto max-w-xl px-3"
        initial={{ y: -24 }}
        animate={{ y: 0 }}
        exit={{ y: -24 }}
        transition={{ type: "spring", stiffness: 420, damping: 36 }}
      >
        <div className="mt-2 rounded-3xl bg-sheet p-5 shadow-xl ring-1 ring-grid">
          <h2 id="report-title" className="font-round text-[20px] font-semibold">
            Report a problem
          </h2>
          <div className="mt-1 line-clamp-2 text-[15px] text-ink-soft">
            <MathText text={target.prompt} />
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            {QUICK.map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => {
                  setNote((n) => (n.trim() ? `${n.trim()}. ${q}` : q));
                  field.current?.focus();
                }}
                className="min-h-[44px] rounded-full bg-grid/60 px-4 text-[15px] text-ink"
              >
                {q}
              </button>
            ))}
          </div>
          <textarea
            ref={field}
            data-testid="report-note"
            value={note}
            onChange={(e) => setNote(e.target.value)}
            rows={3}
            maxLength={1000}
            placeholder="What's wrong? (the right answer, if you know it)"
            className="mt-3 w-full resize-none rounded-2xl bg-paper p-3 text-[17px] text-ink ring-1 ring-grid outline-none focus:ring-2 focus:ring-accent"
          />
          <div className="mt-3 grid grid-cols-2 gap-3">
            <button type="button" onClick={() => onClose(false)} className="min-h-[48px] rounded-2xl font-round text-[17px] font-semibold text-ink-soft ring-1 ring-grid">
              Cancel
            </button>
            <button
              type="button"
              data-testid="report-save"
              disabled={!note.trim() || saving}
              onClick={() => void save()}
              className="min-h-[48px] rounded-2xl bg-accent font-round text-[17px] font-semibold text-accent-ink disabled:opacity-40"
            >
              Save
            </button>
          </div>
          <p className="mt-3 text-[13px] text-ink-soft">Saved on this phone only. Export your reports from Profile.</p>
        </div>
      </motion.div>
    </motion.div>
  );
}
