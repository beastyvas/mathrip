import { useState } from "react";
import { useMathField } from "./MathInput";

type Action =
  | { insert: string }
  | { command: "deleteBackward" | "moveToPreviousChar" | "moveToNextChar" }
  | { page: number };

interface Key {
  label: string;
  aria: string;
  action: Action;
  tone?: "op" | "fn" | "nav";
  span?: number;
}

const k = (label: string, insert: string, aria = label, tone?: Key["tone"]): Key => ({ label, aria, action: { insert }, tone });
const BACK: Key = { label: "⌫", aria: "Delete", action: { command: "deleteBackward" }, tone: "nav" };
const LEFT: Key = { label: "←", aria: "Move left", action: { command: "moveToPreviousChar" }, tone: "nav" };
const RIGHT: Key = { label: "→", aria: "Move right", action: { command: "moveToNextChar" }, tone: "nav" };
const FRAC = k("a/b", "\\frac{#@}{#?}", "Fraction", "op");

const NUMERIC: Key[][] = [
  [k("7", "7"), k("8", "8"), k("9", "9"), BACK],
  [k("4", "4"), k("5", "5"), k("6", "6"), k("−", "-", "Minus", "op")],
  [k("1", "1"), k("2", "2"), k("3", "3"), FRAC],
  [k("0", "0"), k(".", ".", "Decimal point"), LEFT, RIGHT],
];

const EXPRESSION: Key[][][] = [
  [
    [k("7", "7"), k("8", "8"), k("9", "9"), k("÷", "\\div", "Divide", "op"), FRAC, BACK],
    [k("4", "4"), k("5", "5"), k("6", "6"), k("×", "\\times", "Times", "op"), k("xⁿ", "#@^{#?}", "Power", "op"), k("(", "(", "Open bracket", "op")],
    [k("1", "1"), k("2", "2"), k("3", "3"), k("−", "-", "Minus", "op"), k("x", "x", "x", "fn"), k(")", ")", "Close bracket", "op")],
    [k("0", "0"), k(".", ".", "Decimal point"), LEFT, RIGHT, k("+", "+", "Plus", "op"), { label: "f(x)", aria: "More keys", action: { page: 1 }, tone: "nav" }],
  ],
  [
    [k("x", "x", "x", "fn"), k("y", "y", "y", "fn"), k("π", "\\pi", "Pi", "fn"), k("e", "\\exponentialE", "e", "fn"), k("√", "\\sqrt{#?}", "Square root", "fn"), BACK],
    [k("sin", "\\sin(#?)", "sine", "fn"), k("cos", "\\cos(#?)", "cosine", "fn"), k("tan", "\\tan(#?)", "tangent", "fn"), k("ln", "\\ln(#?)", "natural log", "fn"), k("x²", "#@^{2}", "Squared", "op"), k("(", "(", "Open bracket", "op")],
    [k("+", "+", "Plus", "op"), k("−", "-", "Minus", "op"), k("×", "\\times", "Times", "op"), k("÷", "\\div", "Divide", "op"), FRAC, k(")", ")", "Close bracket", "op")],
    [LEFT, RIGHT, k("xⁿ", "#@^{#?}", "Power", "op"), k("|x|", "\\left|#?\\right|", "Absolute value", "fn"), { label: "123", aria: "Number keys", action: { page: 0 }, tone: "nav", span: 2 }],
  ],
];

const TONE: Record<NonNullable<Key["tone"]> | "digit", string> = {
  digit: "bg-sheet text-ink",
  op: "bg-accent/12 text-accent",
  fn: "bg-sheet text-accent",
  nav: "bg-grid/70 text-ink-soft",
};

/** On-screen math keys sized for thumbs. Always in the layout for input steps, so nothing jumps. */
export function MathKeypad({ kind, disabled }: { kind: "numeric" | "expression"; disabled: boolean }) {
  const field = useMathField();
  const [page, setPage] = useState(0);
  const rows = kind === "numeric" ? NUMERIC : EXPRESSION[page]!;
  const cols = rows[0]!.reduce((n, key) => n + (key.span ?? 1), 0);

  function press(key: Key) {
    if (disabled) return;
    const a = key.action;
    if ("page" in a) {
      setPage(a.page);
      return;
    }
    const mf = field.current;
    if (!mf) return;
    if ("insert" in a) mf.insert(a.insert, { format: "latex", focus: true, scrollIntoView: true });
    else mf.executeCommand(a.command);
    mf.focus();
    mf.dispatchEvent(new Event("input", { bubbles: true }));
  }

  return (
    <div
      className="no-select grid gap-1.5"
      style={{ gridTemplateColumns: `repeat(${cols}, minmax(0, 1fr))` }}
      data-testid="keypad"
      aria-label="Math keys"
    >
      {rows.flat().map((key, i) => (
        <button
          key={`${page}-${i}`}
          type="button"
          aria-label={key.aria}
          data-key={key.aria}
          disabled={disabled}
          onPointerDown={(e) => e.preventDefault() /* keep the field focused */}
          onClick={() => press(key)}
          style={key.span ? { gridColumn: `span ${key.span}` } : undefined}
          className={`h-12 rounded-xl font-round text-[20px] font-semibold shadow-[0_1px_0_var(--color-grid)] transition-transform active:scale-95 disabled:opacity-50 ${TONE[key.tone ?? "digit"]} ${key.label.length > 2 ? "text-[16px]" : ""}`}
        >
          {key.label}
        </button>
      ))}
    </div>
  );
}
