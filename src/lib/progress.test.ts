import "fake-indexeddb/auto";
import { beforeEach, describe, expect, it } from "vitest";
import { db } from "../db/db";
import { backfillSkillStates, completeLesson, currentStreak, exportProgress, finishReviewSession, importProgress, recordAttempt, resetProgress, saveReport, exportReports, reviewsDue, saveUnitReview, savePlacement, streakState, unitReviewBest } from "./progress";
import { Rating } from "./srs";

beforeEach(async () => {
  await Promise.all(db.tables.map((t) => t.clear()));
});

describe("progress", () => {
  it("records a completed lesson and keeps the best accuracy", async () => {
    await completeLesson("slope", 0.9, 1000);
    const p = await completeLesson("slope", 0.5, 2000);
    expect(p.bestAccuracy).toBe(0.9);
    expect(p.completions).toBe(2);
  });

  it("counts a streak day after a lesson", async () => {
    expect(await currentStreak()).toBe(0);
    await completeLesson("slope", 1, 1000);
    expect(await currentStreak()).toBe(1);
  });

  it("counts a streak day after 3 correct problems", async () => {
    const base = { skillId: "s", stepId: "s-s01", source: "lesson" as const, response: "1", hintsUsed: 0, attemptNumber: 1 };
    await recordAttempt({ ...base, correct: true });
    await recordAttempt({ ...base, correct: false });
    await recordAttempt({ ...base, correct: true });
    expect(await currentStreak()).toBe(0);
    await recordAttempt({ ...base, correct: true });
    expect(await currentStreak()).toBe(1);
  });

  it("round-trips export and import", async () => {
    await completeLesson("slope", 0.75, 1000);
    const backup = JSON.parse(JSON.stringify(await exportProgress()));
    await Promise.all(db.tables.map((t) => t.clear()));
    await importProgress(backup);
    expect((await db.lessonProgress.get("slope"))?.bestAccuracy).toBe(0.75);
  });

  it("rejects files that aren't backups", async () => {
    await expect(importProgress({ hello: 1 })).rejects.toThrow("isn't an Axiom progress backup");
  });
});

describe("review scheduling", () => {
  const perf = { accuracy: 2 / 9, hintsUsed: 0, items: 9, durationMs: 90_000 };

  it("schedules a skill when its lesson is completed", async () => {
    await completeLesson("order-of-operations", perf.accuracy, 1000, perf);
    const st = await db.skillStates.get("order-of-operations");
    expect(st).toBeDefined();
    expect(st!.difficulty).toBe(2);
    expect(st!.due).toBeGreaterThan(Date.now());
    expect(await db.reviewLogs.count()).toBe(1);
  });

  it("counts due skills that have review problems", async () => {
    await completeLesson("order-of-operations", 1, 1000, { ...perf, accuracy: 1 });
    expect(await reviewsDue()).toBe(0);
    expect(await reviewsDue(Date.now() + 400 * 86_400_000)).toBe(1);
  });

  it("finishes a review session: levels, ratings, a charge", async () => {
    await completeLesson("order-of-operations", 1, 1000, { ...perf, accuracy: 1 });
    const a = { skillId: "order-of-operations", problemId: "p", difficulty: 3, hintsUsed: 0, ms: 5000 };
    const ratings = await finishReviewSession([
      { ...a, correct: true },
      { ...a, correct: true },
      { ...a, correct: true },
    ]);
    expect(ratings.get("order-of-operations")).toBe(Rating.Easy);
    const st = await db.skillStates.get("order-of-operations");
    expect(st!.difficulty).toBe(4);
    expect(st!.run).toBe(1);
    expect((await streakState()).charges).toBe(1);
  });

  it("drops a level on misses and rates Again", async () => {
    await completeLesson("order-of-operations", 1, 1000, { ...perf, accuracy: 1 });
    const a = { skillId: "order-of-operations", problemId: "p", difficulty: 3, hintsUsed: 0, ms: 5000 };
    const ratings = await finishReviewSession([
      { ...a, correct: false },
      { ...a, correct: false },
      { ...a, correct: true },
    ]);
    expect(ratings.get("order-of-operations")).toBe(Rating.Again);
    expect((await db.skillStates.get("order-of-operations"))!.difficulty).toBe(1);
  });

  it("puts known placement skills with problems into review", async () => {
    await savePlacement({ known: ["integers-add-subtract", "no-such-skill"], unknown: [], answers: [] });
    expect(await db.skillStates.get("integers-add-subtract")).toBeDefined();
    expect(await db.skillStates.get("no-such-skill")).toBeUndefined();
  });

  it("keeps the best unit review score", async () => {
    await saveUnitReview("u1", 0.7, []);
    await saveUnitReview("u1", 0.9, []);
    expect((await unitReviewBest()).get("u1")).toBe(0.9);
  });
});

describe("backfill", () => {
  it("schedules lessons finished before review existed, once", async () => {
    const finished = Date.now() - 5 * 86_400_000;
    await db.lessonProgress.put({ skillId: "order-of-operations", status: "done", bestAccuracy: 2 / 9, completions: 1, lastCompletedAt: finished, lastDurationMs: 1 });
    await db.lessonProgress.put({ skillId: "no-such-skill", status: "done", bestAccuracy: 1, completions: 1, lastCompletedAt: finished, lastDurationMs: 1 });
    expect(await backfillSkillStates()).toBe(1);
    expect(await backfillSkillStates()).toBe(0);
    const st = await db.skillStates.get("order-of-operations");
    expect(st!.due).toBeLessThanOrEqual(Date.now());
    expect(await reviewsDue()).toBe(1);
  });
});

describe("reset and reports", () => {
  const report = { stepId: "slope-s03", skillId: "slope", where: "lesson", prompt: "Find the slope", note: "  answer looks wrong  " };

  it("saves a trimmed report and exports it", async () => {
    await saveReport(report, 1000);
    const out = await exportReports();
    expect(out.kind).toBe("reports");
    expect(out.reports).toHaveLength(1);
    expect(out.reports[0]).toMatchObject({ stepId: "slope-s03", note: "answer looks wrong", at: 1000 });
  });

  it("reset erases progress but keeps reports", async () => {
    await completeLesson("slope", 1, 1000);
    await saveReport(report);
    await resetProgress();
    expect(await db.lessonProgress.count()).toBe(0);
    expect(await db.dailyActivity.count()).toBe(0);
    expect(await currentStreak()).toBe(0);
    expect(await db.reports.count()).toBe(1);
  });

  it("backups carry reports, and an older backup without them leaves reports alone", async () => {
    await saveReport(report);
    const backup = await exportProgress();
    expect(backup.tables.reports).toHaveLength(1);
    const older: Partial<typeof backup.tables> = { ...backup.tables };
    delete older.reports;
    await importProgress({ ...backup, tables: older });
    expect(await db.reports.count()).toBe(1);
  });
});
