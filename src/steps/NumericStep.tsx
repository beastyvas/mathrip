import { useRef } from "react";
import { MathText } from "../components/MathText";
import type { StepProps } from "./types";

/** Number entry. iOS's decimal pad has no minus or slash, so those get their own keys. */
export function NumericStep({ step, value, onChange, result }: StepProps<string>) {
  const input = useRef<HTMLInputElement>(null);
  const locked = result !== null;
  const v = value ?? "";

  function insert(s: string) {
    if (locked) return;
    if (s === "-") onChange(v.startsWith("-") ? v.slice(1) : `-${v}`);
    else onChange(v + s);
    input.current?.focus({ preventScroll: true });
  }

  const ring = result ? (result.correct ? "ring-2 ring-good" : "ring-2 ring-miss") : "ring-1 ring-grid focus-within:ring-2 focus-within:ring-accent";

  return (
    <div className="space-y-5">
      <MathText text={step.prompt} className="text-[19px] leading-relaxed" />
      <div className={`flex items-center gap-2 rounded-2xl bg-sheet p-2 ${ring}`}>
        <input
          ref={input}
          data-testid="numeric-input"
          aria-label="Your answer"
          value={v}
          readOnly={locked}
          onChange={(e) => onChange(e.target.value)}
          inputMode="decimal"
          autoComplete="off"
          autoCorrect="off"
          spellCheck={false}
          enterKeyHint="done"
          placeholder="Your answer"
          className="min-h-[44px] min-w-0 flex-1 bg-transparent px-2 font-round text-[22px] tabular-nums outline-none placeholder:text-ink-soft/60"
        />
        {[
          ["-", "\u2212", "Toggle negative"],
          ["/", "/", "Fraction bar"],
        ].map(([s, label, aria]) => (
          <button
            key={s}
            type="button"
            aria-label={aria}
            onPointerDown={(e) => e.preventDefault() /* keep the keyboard open */}
            onClick={() => insert(s!)}
            className="h-11 w-11 shrink-0 rounded-xl bg-paper font-round text-[20px] font-semibold text-ink ring-1 ring-grid"
          >
            {label}
          </button>
        ))}
      </div>
    </div>
  );
}
