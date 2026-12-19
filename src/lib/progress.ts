import { ContentStore } from "../content/store";
import { db, type Attempt, type LessonProgress, type Placement, type Report, type SkillState } from "../db/db";
import { localDay } from "./dates";
import { adjustDifficulty, masteryScore, Rating, ratingFor, schedule, type Grade, type Performance } from "./srs";
import { computeStreak, type StreakState } from "./streak";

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

/**
 * Mark a lesson done and (with its performance) schedule the skill for spaced review.
 * New skills start reviewing at level 2, or 3 after a clean lesson.
 */
export async function completeLesson(skillId: string, accuracy: number, durationMs: number, perf?: Performance): Promise<LessonProgress> {
  const day = localDay();
  return db.transaction("rw", [db.lessonProgress, db.dailyActivity, db.skillStates, db.reviewLogs], async () => {
    if (perf) await rateSkill(skillId, ratingFor(perf), { startLevel: perf.accuracy >= 0.9 ? 3 : 2 });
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

/** Streak, longest run and banked charges, replayed from daily activity in local time. */
export async function streakState(): Promise<StreakState> {
  return computeStreak(await db.dailyActivity.toArray(), localDay());
}

export async function currentStreak(): Promise<number> {
  return (await streakState()).current;
}

/** Apply an FSRS rating to a skill's card and log it. Keeps level, run and mastery. */
export async function rateSkill(
  skillId: string,
  rating: Grade,
  opts: { now?: Date; startLevel?: number; level?: number; run?: number; mastery?: number } = {},
): Promise<SkillState> {
  const now = opts.now ?? new Date();
  return db.transaction("rw", db.skillStates, db.reviewLogs, async () => {
    const prev = await db.skillStates.get(skillId);
    const s = schedule(prev?.card, rating, now);
    const next: SkillState = {
      skillId,
      due: s.due,
      card: s.cardJson,
      difficulty: opts.level ?? prev?.difficulty ?? opts.startLevel ?? 1,
      run: opts.run ?? prev?.run ?? 0,
      masteryScore: opts.mastery ?? prev?.masteryScore ?? 0,
      lastReviewedAt: now.getTime(),
    };
    await db.skillStates.put(next);
    await db.reviewLogs.add({ skillId, rating, at: now.getTime(), log: JSON.stringify(s.log) });
    return next;
  });
}

/**
 * Lessons finished before review scheduling existed have no card. Rate them once from their
 * best accuracy as of when they were finished, so they enter the review cycle on time.
 */
export async function backfillSkillStates(): Promise<number> {
  const lessons = await db.lessonProgress.toArray();
  let added = 0;
  for (const l of lessons) {
    if (!ContentStore.hasReview(l.skillId) || (await db.skillStates.get(l.skillId))) continue;
    const rating = ratingFor({ accuracy: l.bestAccuracy, hintsUsed: 0, items: 1, durationMs: 0 });
    await rateSkill(l.skillId, rating, { now: new Date(l.lastCompletedAt), startLevel: l.bestAccuracy >= 0.9 ? 3 : 2 });
    added++;
  }
  return added;
}

export async function skillMastery(skillId: string): Promise<number> {
  return masteryScore(await db.attempts.where("skillId").equals(skillId).toArray());
}

export interface ReviewAnswer {
  skillId: string;
  problemId: string;
  difficulty: number;
  correct: boolean;
  hintsUsed: number;
  ms: number;
}

/**
 * Close a review session: per skill, rate from how it went, step its level up or down
 * answer by answer, refresh mastery, and bank one streak charge for the day.
 */
export async function finishReviewSession(answers: ReviewAnswer[], now = new Date()): Promise<Map<string, Grade>> {
  const bySkill = new Map<string, ReviewAnswer[]>();
  for (const a of answers) bySkill.set(a.skillId, [...(bySkill.get(a.skillId) ?? []), a]);
  const ratings = new Map<string, Grade>();
  await db.transaction("rw", [db.skillStates, db.reviewLogs, db.attempts, db.dailyActivity], async () => {
    for (const [skillId, list] of bySkill) {
      const prev = await db.skillStates.get(skillId);
      let level = prev?.difficulty ?? 1;
      let run = prev?.run ?? 0;
      for (const a of list) ({ level, run } = adjustDifficulty(level, run, a.correct, a.hintsUsed));
      const rating = ratingFor({
        accuracy: list.filter((a) => a.correct).length / list.length,
        hintsUsed: list.reduce((n, a) => n + a.hintsUsed, 0),
        items: list.length,
        durationMs: list.reduce((n, a) => n + a.ms, 0),
      });
      ratings.set(skillId, rating);
      await rateSkill(skillId, rating, { now, level, run, mastery: await skillMastery(skillId) });
    }
    const day = localDay(now);
    const cur = await db.dailyActivity.get(day);
    await db.dailyActivity.put({
      day,
      problemsSolved: cur?.problemsSolved ?? 0,
      lessonsCompleted: cur?.lessonsCompleted ?? 0,
      reviewSessions: (cur?.reviewSessions ?? 0) + 1,
    });
  });
  return ratings;
}

/** Record a unit review score. Passing it (85%+) opens the next unit. Also earns a charge. */
export async function saveUnitReview(unitId: string, score: number, skillIds: string[], now = new Date()): Promise<void> {
  await db.transaction("rw", [db.unitReviews, db.skillStates, db.attempts, db.dailyActivity], async () => {
    await db.unitReviews.add({ unitId, score, at: now.getTime() });
    for (const id of skillIds) {
      const st = await db.skillStates.get(id);
      if (st) await db.skillStates.put({ ...st, masteryScore: await skillMastery(id) });
    }
    const day = localDay(now);
    const cur = await db.dailyActivity.get(day);
    await db.dailyActivity.put({
      day,
      problemsSolved: cur?.problemsSolved ?? 0,
      lessonsCompleted: cur?.lessonsCompleted ?? 0,
      reviewSessions: (cur?.reviewSessions ?? 0) + 1,
    });
  });
}

export async function unitReviewBest(): Promise<Map<string, number>> {
  const best = new Map<string, number>();
  for (const r of await db.unitReviews.toArray()) best.set(r.unitId, Math.max(best.get(r.unitId) ?? 0, r.score));
  return best;
}

/** Save a finished placement test; its answers are logged as attempts (they don't count toward the streak). */
export async function savePlacement(p: Omit<Placement, "id" | "at">, difficultyOf: (itemId: string) => number | undefined = () => undefined): Promise<void> {
  const at = Date.now();
  await db.transaction("rw", [db.placements, db.attempts, db.skillStates, db.reviewLogs], async () => {
    // Known skills with review problems join the review cycle, starting at level 3.
    for (const id of p.known) {
      if (ContentStore.hasReview(id) && !(await db.skillStates.get(id))) await rateSkill(id, Rating.Good, { startLevel: 3 });
    }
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
        difficulty: difficultyOf(a.itemId),
      })),
    );
  });
}

export async function latestPlacement(): Promise<Placement | null> {
  return (await db.placements.orderBy("at").last()) ?? null;
}

/** Skills due now that have review problems. */
export async function dueStates(now = Date.now()): Promise<SkillState[]> {
  const states = await db.skillStates.where("due").belowOrEqual(now).toArray();
  return states.filter((s) => ContentStore.hasReview(s.skillId)).sort((a, b) => a.due - b.due);
}

export async function reviewsDue(now = Date.now()): Promise<number> {
  return Math.min(15, (await dueStates(now)).length);
}

/* ---------- Backup ---------- */

const TABLES = ["lessonProgress", "attempts", "skillStates", "reviewLogs", "dailyActivity", "streak", "hintCache", "placements", "unitReviews", "reports"] as const;
/** Learning progress: everything a reset erases. Problem reports are kept. */
const PROGRESS_TABLES = TABLES.filter((t) => t !== "reports");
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
      const rows = (tables as Partial<Record<TableName, unknown>>)[t];
      if (!Array.isArray(rows)) continue;
      await db.table(t).clear();
      await db.table(t).bulkPut(rows);
    }
  });
}

/** Erase all learning progress on this device. Settings and problem reports stay. */
export async function resetProgress(): Promise<void> {
  await db.transaction("rw", PROGRESS_TABLES.map((t) => db.table(t)), async () => {
    for (const t of PROGRESS_TABLES) await db.table(t).clear();
  });
}

/* ---------- Problem reports ---------- */

export async function saveReport(r: Omit<Report, "id" | "at">, now = Date.now()): Promise<void> {
  await db.reports.add({ ...r, note: r.note.trim(), at: now });
}

export async function exportReports() {
  const reports = await db.reports.orderBy("at").toArray();
  return { app: "axiom", kind: "reports", exportedAt: new Date().toISOString(), reports };
}

/** Share sheet on iPhone when available, else a download. */
export async function shareOrDownloadJson(data: unknown, name: string, title: string): Promise<"shared" | "downloaded"> {
  const file = new File([JSON.stringify(data, null, 2)], name, { type: "application/json" });
  if (navigator.canShare?.({ files: [file] })) {
    try {
      await navigator.share({ files: [file], title });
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

export async function shareOrDownloadBackup(): Promise<"shared" | "downloaded"> {
  return shareOrDownloadJson(await exportProgress(), `axiom-progress-${localDay()}.json`, "Axiom progress");
}

export async function shareOrDownloadReports(): Promise<"shared" | "downloaded"> {
  return shareOrDownloadJson(await exportReports(), `axiom-reports-${localDay()}.json`, "Axiom problem reports");
}
