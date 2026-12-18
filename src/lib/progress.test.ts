import "fake-indexeddb/auto";
import { beforeEach, describe, expect, it } from "vitest";
import { db } from "../db/db";
import { completeLesson, currentStreak, exportProgress, importProgress, recordAttempt } from "./progress";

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
