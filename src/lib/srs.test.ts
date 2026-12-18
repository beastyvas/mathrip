import { describe, expect, it } from "vitest";
import { adjustDifficulty, masteryScore, parseCard, Rating, ratingFor, retrievability, schedule, type Grade } from "./srs";

const perf = (accuracy: number, hintsUsed = 0, secondsPerItem = 10, items = 10) => ({
  accuracy,
  hintsUsed,
  items,
  durationMs: secondsPerItem * items * 1000,
});

describe("ratingFor", () => {
  it("is Again under 60% right", () => {
    expect(ratingFor(perf(0.59))).toBe(Rating.Again);
    expect(ratingFor(perf(2 / 9))).toBe(Rating.Again);
  });
  it("is Hard with 2+ hints or when slow", () => {
    expect(ratingFor(perf(0.9, 2))).toBe(Rating.Hard);
    expect(ratingFor(perf(1, 0, 61))).toBe(Rating.Hard);
  });
  it("is Good with at most one hint", () => {
    expect(ratingFor(perf(0.8, 1))).toBe(Rating.Good);
    expect(ratingFor(perf(0.6))).toBe(Rating.Good);
    expect(ratingFor(perf(1, 1))).toBe(Rating.Good);
  });
  it("is Easy only when perfect, hint-free and fast", () => {
    expect(ratingFor(perf(1, 0, 20))).toBe(Rating.Easy);
    expect(ratingFor(perf(1, 0, 25))).toBe(Rating.Good);
  });
  it("handles a session with no items", () => {
    expect(ratingFor({ accuracy: 1, hintsUsed: 0, items: 0, durationMs: 0 })).toBe(Rating.Easy);
  });
});

describe("schedule", () => {
  const now = new Date("2026-03-01T10:00:00Z");
  it("schedules in whole days and orders ratings by interval", () => {
    const grades: Grade[] = [Rating.Again, Rating.Hard, Rating.Good, Rating.Easy];
    const due = grades.map((r) => schedule(undefined, r, now).due);
    for (let i = 1; i < due.length; i++) expect(due[i]!).toBeGreaterThanOrEqual(due[i - 1]!);
    expect(due[0]!).toBeGreaterThanOrEqual(now.getTime() + 86_400_000 - 1);
  });
  it("round-trips the card through JSON", () => {
    const first = schedule(undefined, Rating.Good, now);
    const card = parseCard(first.cardJson)!;
    expect(card.due.getTime()).toBe(first.due);
    const later = new Date(first.due);
    const second = schedule(first.cardJson, Rating.Good, later);
    expect(second.due - later.getTime()).toBeGreaterThan(first.due - now.getTime());
  });
  it("tracks retrievability falling over time", () => {
    const s = schedule(undefined, Rating.Good, now);
    expect(retrievability(undefined, now)).toBe(0);
    const soon = retrievability(s.cardJson, new Date(now.getTime() + 86_400_000));
    const late = retrievability(s.cardJson, new Date(now.getTime() + 30 * 86_400_000));
    expect(soon).toBeGreaterThan(late);
  });
  it("ignores a corrupt card", () => {
    expect(parseCard("{nope")).toBeNull();
  });
});

describe("adjustDifficulty", () => {
  it("steps up after two clean correct in a row", () => {
    let s = { level: 2, run: 0 };
    s = adjustDifficulty(s.level, s.run, true, 0);
    expect(s).toEqual({ level: 2, run: 1 });
    s = adjustDifficulty(s.level, s.run, true, 0);
    expect(s).toEqual({ level: 3, run: 0 });
  });
  it("resets the run when a hint was used", () => {
    expect(adjustDifficulty(2, 1, true, 1)).toEqual({ level: 2, run: 0 });
  });
  it("steps down after a miss, never below 1", () => {
    expect(adjustDifficulty(3, 1, false, 0)).toEqual({ level: 2, run: 0 });
    expect(adjustDifficulty(1, 0, false, 0)).toEqual({ level: 1, run: 0 });
  });
  it("never goes above 5", () => {
    expect(adjustDifficulty(5, 1, true, 0)).toEqual({ level: 5, run: 0 });
  });
});

describe("masteryScore", () => {
  const a = (correct: boolean, difficulty: number, at: number, attemptNumber = 1) => ({ correct, difficulty, at, attemptNumber });
  it("uses only first tries at difficulty 3+", () => {
    expect(masteryScore([a(true, 2, 1), a(false, 1, 2)])).toBe(0);
    expect(masteryScore([a(true, 3, 1), a(false, 4, 2), a(true, 4, 3, 2)])).toBe(0.5);
  });
  it("looks at the last 10 only", () => {
    const old = Array.from({ length: 10 }, (_, i) => a(false, 3, i));
    const recent = Array.from({ length: 10 }, (_, i) => a(true, 3, 100 + i));
    expect(masteryScore([...old, ...recent])).toBe(1);
  });
});
