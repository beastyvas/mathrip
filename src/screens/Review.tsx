import { reviewsDue } from "../lib/progress";
import { useLive } from "../lib/useLive";

export function Review() {
  const due = useLive(() => reviewsDue(), [], 0);
  return (
    <div className="scroll-area h-full px-5 pb-8">
      <h1 className="pt-4 font-round text-[32px] font-bold">Review</h1>
      <div className="mt-6 rounded-3xl bg-sheet p-6 ring-1 ring-grid">
        <p className="font-round text-[20px] font-semibold">{due > 0 ? `${due} skills due` : "Nothing due yet"}</p>
        <p className="mt-2 text-[16px] text-ink-soft">
          Finish lessons to add their skills here. Spaced review mixes old skills back in right before you'd forget them.
        </p>
      </div>
    </div>
  );
}
