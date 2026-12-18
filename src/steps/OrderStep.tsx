import { Reorder } from "framer-motion";
import { useEffect } from "react";
import { MathText } from "../components/MathText";
import { correctOrder, initialOrder } from "../graders/order";
import { sounds } from "../lib/sound";
import type { StepProps } from "./types";

/**
 * Drag to reorder. Items take the touch directly (touch-action: none), so a finger
 * drags them without scrolling the page; the space around the list still scrolls.
 */
export function OrderStep({ step, value, onChange, result }: StepProps<number[]>) {
  const order = value ?? initialOrder(step);
  const locked = result !== null;
  const key = correctOrder(step);

  useEffect(() => {
    if (value === null) onChange(initialOrder(step));
  }, [value, step, onChange]);

  function move(from: number, to: number) {
    if (locked || to < 0 || to >= order.length) return;
    const next = [...order];
    const [item] = next.splice(from, 1);
    next.splice(to, 0, item!);
    sounds.tap();
    onChange(next);
  }

  return (
    <div className="space-y-5">
      <MathText text={step.prompt} className="text-[19px] leading-relaxed" />
      <p className="text-[15px] text-ink-soft">Drag to put them in order.</p>
      <Reorder.Group axis="y" values={order} onReorder={(next) => !locked && onChange(next)} className="space-y-3" data-testid="order-list">
        {order.map((choiceIndex, pos) => {
          const tone = result
            ? key[pos] === choiceIndex
              ? "ring-2 ring-good bg-good-wash"
              : "ring-2 ring-miss bg-miss-wash"
            : "ring-1 ring-grid bg-sheet";
          return (
            <Reorder.Item
              key={choiceIndex}
              value={choiceIndex}
              drag={locked ? false : "y"}
              whileDrag={{ scale: 1.03, boxShadow: "0 12px 28px rgba(15,20,36,0.18)", zIndex: 5 }}
              onDragStart={() => sounds.tap()}
              data-testid={`order-item-${choiceIndex}`}
              className={`no-select relative flex min-h-[56px] touch-none items-center gap-3 rounded-2xl py-2 pr-2 pl-4 text-[17px] ${tone} ${locked ? "" : "cursor-grab active:cursor-grabbing"}`}
            >
              <span className="w-5 shrink-0 font-round text-[15px] font-bold text-ink-soft">{pos + 1}</span>
              <MathText text={step.choices?.[choiceIndex]?.text ?? ""} inline className="min-w-0 flex-1" />
              <span className="flex shrink-0">
                <button
                  type="button"
                  aria-label="Move up"
                  disabled={locked || pos === 0}
                  onPointerDown={(e) => e.stopPropagation()}
                  onClick={() => move(pos, pos - 1)}
                  className="grid h-11 w-11 place-items-center rounded-xl text-ink-soft disabled:opacity-30"
                >
                  <Chevron up />
                </button>
                <button
                  type="button"
                  aria-label="Move down"
                  disabled={locked || pos === order.length - 1}
                  onPointerDown={(e) => e.stopPropagation()}
                  onClick={() => move(pos, pos + 1)}
                  className="grid h-11 w-11 place-items-center rounded-xl text-ink-soft disabled:opacity-30"
                >
                  <Chevron />
                </button>
              </span>
            </Reorder.Item>
          );
        })}
      </Reorder.Group>
    </div>
  );
}

function Chevron({ up = false }: { up?: boolean }) {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" style={up ? { transform: "rotate(180deg)" } : undefined}>
      <path d="M3.5 6l4.5 4.5L12.5 6" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
