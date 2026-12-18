import { AnimatePresence, motion } from "framer-motion";
import { lazy, Suspense, useState } from "react";
import { TabBar, TABS, type Tab } from "./components/TabBar";
import { UpdateToast } from "./components/UpdateToast";
import { completeLesson } from "./lib/progress";
import { Home } from "./screens/Home";
import { Learn } from "./screens/Learn";
import { LessonComplete, summarize } from "./screens/LessonComplete";
import type { LessonResult } from "./screens/LessonPlayer";
import { Profile } from "./screens/Profile";
import { Review } from "./screens/Review";

// The player carries the math field and parser; it loads on first use and is precached for offline.
const LessonPlayer = lazy(() => import("./screens/LessonPlayer").then((m) => ({ default: m.LessonPlayer })));
const PlacementTest = lazy(() => import("./screens/PlacementTest").then((m) => ({ default: m.PlacementTest })));

type Overlay = { kind: "lesson"; skillId: string } | { kind: "complete"; result: LessonResult } | { kind: "placement" } | null;

export function App() {
  const [tab, setTab] = useState<Tab>("home");
  const [dir, setDir] = useState(1);
  const [overlay, setOverlay] = useState<Overlay>(null);

  function go(t: Tab) {
    setDir(TABS.indexOf(t) >= TABS.indexOf(tab) ? 1 : -1);
    setTab(t);
  }
  const openLesson = (skillId: string) => setOverlay({ kind: "lesson", skillId });
  const openPlacement = () => setOverlay({ kind: "placement" });

  async function finishLesson(result: LessonResult) {
    await completeLesson(result.skillId, summarize(result).accuracy, result.durationMs);
    setOverlay({ kind: "complete", result });
  }

  return (
    <div className="graph-paper relative h-dvh overflow-hidden">
      <UpdateToast />
      <div className="safe-top flex h-full flex-col">
        <main className="relative flex-1 overflow-hidden">
          <AnimatePresence initial={false} custom={dir} mode="popLayout">
            <motion.div
              key={tab}
              custom={dir}
              variants={{
                enter: (d: number) => ({ x: `${d * 30}%`, opacity: 0 }),
                center: { x: 0, opacity: 1 },
                exit: (d: number) => ({ x: `${d * -30}%`, opacity: 0 }),
              }}
              initial="enter"
              animate="center"
              exit="exit"
              transition={{ type: "spring", stiffness: 380, damping: 36 }}
              className="absolute inset-0 mx-auto max-w-xl"
            >
              {tab === "home" && <Home onOpenLesson={openLesson} onOpenReview={() => go("review")} onOpenLearn={() => go("learn")} onOpenPlacement={openPlacement} />}
              {tab === "learn" && <Learn onOpenLesson={openLesson} />}
              {tab === "review" && <Review />}
              {tab === "profile" && <Profile onOpenPlacement={openPlacement} />}
            </motion.div>
          </AnimatePresence>
        </main>
        <TabBar tab={tab} onChange={go} />
      </div>

      <AnimatePresence>
        {overlay && (
          <motion.div
            key={overlay.kind === "lesson" ? `lesson-${overlay.skillId}` : overlay.kind}
            initial={{ y: "100%" }}
            animate={{ y: 0 }}
            exit={{ y: "100%" }}
            transition={{ type: "spring", stiffness: 320, damping: 36 }}
            className="absolute inset-0 z-20"
          >
            {overlay.kind === "lesson" ? (
              <Suspense fallback={<div className="graph-paper h-dvh" />}>
                <LessonPlayer skillId={overlay.skillId} onExit={() => setOverlay(null)} onDone={(r) => void finishLesson(r)} />
              </Suspense>
            ) : overlay.kind === "placement" ? (
              <Suspense fallback={<div className="graph-paper h-dvh" />}>
                <PlacementTest
                  onExit={() => setOverlay(null)}
                  onDone={() => {
                    setOverlay(null);
                    go("learn");
                  }}
                />
              </Suspense>
            ) : (
              <LessonComplete result={overlay.result} onDone={() => setOverlay(null)} />
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
