import { AnimatePresence, motion } from "framer-motion";
import { useRegisterSW } from "virtual:pwa-register/react";

/** Shows when a new version has been downloaded; the user chooses when to reload. */
export function UpdateToast() {
  const {
    needRefresh: [needRefresh, setNeedRefresh],
    updateServiceWorker,
  } = useRegisterSW({
    onRegisteredSW(_url, reg) {
      // Check for a new version hourly while the app stays open.
      if (reg) setInterval(() => void reg.update(), 60 * 60 * 1000);
    },
  });

  return (
    <AnimatePresence>
      {needRefresh && (
        <motion.div
          role="status"
          initial={{ y: -80, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: -80, opacity: 0 }}
          className="fixed inset-x-3 top-[calc(env(safe-area-inset-top)+8px)] z-50 mx-auto flex max-w-md items-center gap-3 rounded-2xl bg-ink py-2 pl-4 pr-2 text-paper shadow-lg"
        >
          <span className="flex-1 text-[15px]">Update available</span>
          <button type="button" onClick={() => setNeedRefresh(false)} className="min-h-[44px] px-3 text-[15px] opacity-70">
            Later
          </button>
          <button type="button" onClick={() => void updateServiceWorker(true)} className="min-h-[44px] rounded-xl bg-paper px-4 font-round text-[15px] font-semibold text-ink">
            Reload
          </button>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
