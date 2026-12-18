import { MathfieldElement } from "mathlive";
import { createContext, useContext, useEffect, useRef, type RefObject } from "react";

// MathLive shares KaTeX's font families; katex.css already loads and precaches them.
MathfieldElement.fontsDirectory = null;
MathfieldElement.soundsDirectory = null;

/** The keypad and the field live in different parts of the layout; this links them. */
export const MathFieldContext = createContext<RefObject<MathfieldElement | null> | null>(null);

export function useMathField() {
  const ref = useContext(MathFieldContext);
  if (!ref) throw new Error("useMathField outside MathFieldContext");
  return ref;
}

/**
 * A MathLive field driven by our own on-screen keypad (MathKeypad). Its keyboard sink is
 * inputmode=none, so iOS never raises the system keyboard and the layout never jumps.
 * A hardware keyboard still types into it directly.
 */
export function MathInput({
  value,
  onChange,
  locked,
  label,
  testId,
}: {
  value: string;
  onChange: (latex: string) => void;
  locked: boolean;
  label: string;
  testId?: string;
}) {
  const host = useRef<HTMLDivElement>(null);
  const shared = useMathField();
  const field = useRef<MathfieldElement | null>(null);
  const changeRef = useRef(onChange);
  useEffect(() => {
    changeRef.current = onChange;
  });

  useEffect(() => {
    const mf = new MathfieldElement();
    mf.setAttribute("math-virtual-keyboard-policy", "manual");
    mf.setAttribute("aria-label", label);
    if (testId) mf.dataset.testid = testId;
    mf.className = "axiom-math-field";
    host.current!.appendChild(mf);
    // Options can only be set once the element is mounted.
    mf.mathVirtualKeyboardPolicy = "manual";
    mf.menuItems = [];
    mf.smartFence = true;
    mf.value = value;
    mf.addEventListener("input", () => changeRef.current(mf.value));
    field.current = mf;
    shared.current = mf;
    requestAnimationFrame(() => mf.focus());
    return () => {
      if (shared.current === mf) shared.current = null;
      mf.remove();
    };
    // The field is created once per step; value changes flow out through "input".
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const mf = field.current;
    if (!mf) return;
    mf.readOnly = locked;
    if (!locked) requestAnimationFrame(() => mf.focus());
  }, [locked]);

  useEffect(() => {
    // Cleared from outside (e.g. "Try again" reset).
    const mf = field.current;
    if (mf && mf.value !== value) mf.value = value;
  }, [value]);

  return <div ref={host} className="min-w-0 flex-1" />;
}
