import { db, type Attempt, type LessonProgress, type Placement } from "../db/db";
import { localDay, streakFromDays } from "./dates";

export async function recordAttempt(a: Omit<Attempt, "id" | "at">): Promise<void> {
  const day = localDay();
  await db.transaction("rw", db.attempts, db.dailyActivity, async () => {
    await db.attempts.add({ ...a, at: Date.now() });
    if (a.correct) {
      const cur = await db.dailyActivity.get(day);
      await db.dailyActivity.put({
        day,
        problemsSolved: (cur?.problemsSolved ?? 0) + 1,
        lessonsCompleted: cur?.lessonsCompleted ?? 0,
      });
    }
  });
}

export async function completeLesson(skillId: string, accuracy: number, durationMs: number): Promise<LessonProgress> {
  const day = localDay();
  return db.transaction("rw", db.lessonProgress, db.dailyActivity, async () => {
    const prev = await db.lessonProgress.get(skillId);
    const next: LessonProgress = {
      skillId,
      status: "done",
      bestAccuracy: Math.max(prev?.bestAccuracy ?? 0, accuracy),
      completions: (prev?.completions ?? 0) + 1,
      lastCompletedAt: Date.now(),
      lastDurationMs: durationMs,
    };
    await db.lessonProgress.put(next);
    const cur = await db.dailyActivity.get(day);
    await db.dailyActivity.put({
      day,
      problemsSolved: cur?.problemsSolved ?? 0,
      lessonsCompleted: (cur?.lessonsCompleted ?? 0) + 1,
    });
    return next;
  });
}

/** A day counts if 3 problems were solved or a lesson was finished (charges come in Phase 4). */
export async function currentStreak(): Promise<number> {
  const days = await db.dailyActivity.toArray();
  const active = days.filter((d) => d.problemsSolved >= 3 || d.lessonsCompleted > 0).map((d) => d.day);
  return streakFromDays(active, localDay());
}

/** Save a finished placement test; its answers are logged as attempts (they don't count toward the streak). */
export async function savePlacement(p: Omit<Placement, "id" | "at">): Promise<void> {
  const at = Date.now();
  await db.transaction("rw", db.placements, db.attempts, async () => {
    await db.placements.add({ ...p, at });
    await db.attempts.bulkAdd(
      p.answers.map((a, i) => ({
        skillId: a.skillId,
        stepId: a.itemId,
        source: "placement" as const,
        correct: a.correct,
        response: a.skipped ? "skipped" : "",
        hintsUsed: 0,
        attemptNumber: 1,
        at: at + i,
      })),
    );
  });
}

export async function latestPlacement(): Promise<Placement | null> {
  return (await db.placements.orderBy("at").last()) ?? null;
}

export async function reviewsDue(now = Date.now()): Promise<number> {
  return db.skillStates.where("due").belowOrEqual(now).count();
}

/* ---------- Backup ---------- */

const TABLES = ["lessonProgress", "attempts", "skillStates", "reviewLogs", "dailyActivity", "streak", "hintCache", "placements"] as const;
type TableName = (typeof TABLES)[number];

export interface Backup {
  app: "axiom";
  version: 1;
  exportedAt: string;
  tables: Record<TableName, unknown[]>;
}

export async function exportProgress(): Promise<Backup> {
  const tables = {} as Backup["tables"];
  for (const t of TABLES) tables[t] = await db.table(t).toArray();
  return { app: "axiom", version: 1, exportedAt: new Date().toISOString(), tables };
}

export async function importProgress(data: unknown): Promise<void> {
  const b = data as Partial<Backup>;
  if (!b || b.app !== "axiom" || b.version !== 1 || typeof b.tables !== "object" || !b.tables) {
    throw new Error("This file isn't an Axiom progress backup.");
  }
  const tables = b.tables;
  await db.transaction("rw", TABLES.map((t) => db.table(t)), async () => {
    for (const t of TABLES) {
      const rows = tables[t];
      if (!Array.isArray(rows)) continue;
      await db.table(t).clear();
      await db.table(t).bulkPut(rows);
    }
  });
}

/** Share sheet on iPhone when available, else a download. */
export async function shareOrDownloadBackup(): Promise<"shared" | "downloaded"> {
  const backup = await exportProgress();
  const name = `axiom-progress-${localDay()}.json`;
  const file = new File([JSON.stringify(backup, null, 2)], name, { type: "application/json" });
  if (navigator.canShare?.({ files: [file] })) {
    try {
      await navigator.share({ files: [file], title: "Axiom progress" });
      return "shared";
    } catch (err) {
      if ((err as DOMException).name === "AbortError") return "shared";
    }
  }
  const url = URL.createObjectURL(file);
  const a = Object.assign(document.createElement("a"), { href: url, download: name });
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  return "downloaded";
}
