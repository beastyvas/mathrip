import type { MathfieldElement } from "mathlive";
import { createContext, useContext, useEffect, useRef, type RefObject } from "react";

let loading: Promise<typeof MathfieldElement> | null = null;

/**
 * MathLive is the biggest library in the app, so it loads on its own after the lesson
 * screen paints. Call early (the lesson does on mount) so the field is ready by the time
 * a problem needs it.
 */
export function loadMathLive(): Promise<typeof MathfieldElement> {
  loading ??= import("mathlive").then(({ MathfieldElement: MF }) => {
    // MathLive shares KaTeX's font families; katex.css already loads and precaches them.
    MF.fontsDirectory = null;
    MF.soundsDirectory = null;
    return MF;
  });
  return loading;
}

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

  const initial = useRef(value);
  useEffect(() => {
    let mf: MathfieldElement | null = null;
    let cancelled = false;
    void loadMathLive().then((MF) => {
      if (cancelled || !host.current) return;
      mf = mount(new MF());
    });
    return () => {
      cancelled = true;
      if (!mf) return;
      if (shared.current === mf) shared.current = null;
      mf.remove();
    };
    // The field is created once per step; value changes flow out through "input".
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function mount(mf: MathfieldElement): MathfieldElement {
    mf.setAttribute("math-virtual-keyboard-policy", "manual");
    mf.setAttribute("aria-label", label);
    if (testId) mf.dataset.testid = testId;
    mf.className = "axiom-math-field";
    host.current!.appendChild(mf);
    // Options can only be set once the element is mounted.
    mf.mathVirtualKeyboardPolicy = "manual";
    mf.menuItems = [];
    mf.smartFence = true;
    mf.value = initial.current;
    mf.readOnly = lockedRef.current;
    mf.addEventListener("input", () => changeRef.current(mf.value));
    field.current = mf;
    shared.current = mf;
    if (!lockedRef.current) requestAnimationFrame(() => mf.focus());
    return mf;
  }

  const lockedRef = useRef(locked);
  useEffect(() => {
    lockedRef.current = locked;
    initial.current = value;
  });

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

  return <div ref={host} className="min-h-[44px] min-w-0 flex-1" />;
}
