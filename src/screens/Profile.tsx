import { useRef, useState } from "react";
import { importProgress, latestPlacement, shareOrDownloadBackup } from "../lib/progress";
import { updateSettings, useSettings } from "../lib/settings";
import { useLive } from "../lib/useLive";

export function Profile({ onOpenPlacement }: { onOpenPlacement: () => void }) {
  const settings = useSettings();
  const fileInput = useRef<HTMLInputElement>(null);
  const [message, setMessage] = useState<string | null>(null);
  const placement = useLive(latestPlacement, [], null);
  const persisted = useLive(async () => (await navigator.storage?.persisted?.()) ?? false, [], false);

  async function onImport(file: File) {
    try {
      await importProgress(JSON.parse(await file.text()));
      setMessage("Progress imported.");
    } catch (e) {
      setMessage(e instanceof SyntaxError ? "That file isn't valid JSON." : (e as Error).message);
    }
  }

  return (
    <div className="scroll-area h-full px-5 pb-8">
      <h1 className="pt-4 font-round text-[32px] font-bold">Profile</h1>

      <section className="mt-6 overflow-hidden rounded-3xl bg-sheet ring-1 ring-grid">
        <label className="flex min-h-[56px] items-center justify-between px-5">
          <span className="text-[17px]">Sound effects</span>
          <input
            type="checkbox"
            role="switch"
            className="h-7 w-12 cursor-pointer appearance-none rounded-full bg-grid transition-colors before:block before:h-6 before:w-6 before:translate-x-0.5 before:rounded-full before:bg-white before:shadow before:transition-transform checked:bg-good checked:before:translate-x-[22px]"
            checked={!settings.muted}
            onChange={(e) => updateSettings({ muted: !e.target.checked })}
          />
        </label>
      </section>

      <h2 className="mt-8 font-round text-[20px] font-semibold">Placement</h2>
      <p className="mt-1 text-[15px] text-ink-soft">
        {placement
          ? `Last taken ${new Date(placement.at).toLocaleDateString()}: ${placement.known.length} skills marked as known.`
          : "Not taken yet. It marks the skills you already know so you can skip ahead."}
      </p>
      <section className="mt-3 overflow-hidden rounded-3xl bg-sheet ring-1 ring-grid">
        <button type="button" data-testid="profile-placement" onClick={onOpenPlacement} className="flex min-h-[56px] w-full items-center px-5 text-left text-[17px] text-accent">
          {placement ? "Retake placement test" : "Take placement test"}
        </button>
      </section>

      <h2 className="mt-8 font-round text-[20px] font-semibold">Your progress</h2>
      <p className="mt-1 text-[15px] text-ink-soft">
        Progress lives only on this device{persisted ? "" : ", and the browser may clear it if storage runs low"}. Save a backup now and then.
      </p>
      <section className="mt-3 overflow-hidden rounded-3xl bg-sheet ring-1 ring-grid">
        <button type="button" onClick={() => void shareOrDownloadBackup()} className="flex min-h-[56px] w-full items-center px-5 text-left text-[17px] text-accent">
          Export backup
        </button>
        <div className="mx-5 h-px bg-grid" />
        <button type="button" onClick={() => fileInput.current?.click()} className="flex min-h-[56px] w-full items-center px-5 text-left text-[17px] text-accent">
          Import backup
        </button>
        <input
          ref={fileInput}
          type="file"
          accept="application/json,.json"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) void onImport(f);
            e.target.value = "";
          }}
        />
      </section>
      {message && (
        <p role="status" className="mt-3 text-[15px] text-ink-soft">
          {message}
        </p>
      )}
    </div>
  );
}
