import { afterEach, describe, expect, it } from "vitest";
import { localDay } from "./dates";
import { computeStreak, heatmap, type DayActivity } from "./streak";

const act = (day: string, problemsSolved = 3, reviewSessions = 0): DayActivity => ({ day, problemsSolved, lessonsCompleted: 0, reviewSessions });

describe("computeStreak", () => {
  it("is zero with no history", () => {
    expect(computeStreak([], "2026-03-10").current).toBe(0);
  });
  it("needs 3 problems or a lesson for a day to count", () => {
    expect(computeStreak([act("2026-03-10", 2)], "2026-03-10").current).toBe(0);
    expect(computeStreak([{ day: "2026-03-10", problemsSolved: 0, lessonsCompleted: 1 }], "2026-03-10").current).toBe(1);
  });
  it("counts consecutive days and keeps yesterday's streak alive today", () => {
    const h = [act("2026-03-07"), act("2026-03-08"), act("2026-03-09")];
    expect(computeStreak(h, "2026-03-09").current).toBe(3);
    expect(computeStreak(h, "2026-03-10").current).toBe(3);
  });
  it("breaks after a missed day without charges", () => {
    const h = [act("2026-03-07"), act("2026-03-08")];
    const s = computeStreak(h, "2026-03-10");
    expect(s.current).toBe(0);
    expect(s.longest).toBe(2);
  });
  it("spends a charge to cover a missed day", () => {
    const h = [act("2026-03-07", 5, 1), act("2026-03-09")];
    const s = computeStreak(h, "2026-03-09");
    expect(s.current).toBe(2);
    expect(s.covered).toEqual(["2026-03-08"]);
    expect(s.charges).toBe(0);
  });
  it("caps charges at 2", () => {
    const h = [act("2026-03-01", 5, 3), act("2026-03-02", 5, 1)];
    expect(computeStreak(h, "2026-03-02").charges).toBe(2);
  });
  it("uses one charge per missed day", () => {
    const h = [act("2026-03-01", 5, 2), act("2026-03-05")];
    // Missed 2, 3 (charges cover them), 4 (none left) -> reset.
    const s = computeStreak(h, "2026-03-05");
    expect(s.covered).toEqual(["2026-03-02", "2026-03-03"]);
    expect(s.current).toBe(1);
  });
  it("crosses month and year boundaries", () => {
    const h = [act("2025-12-31"), act("2026-01-01")];
    expect(computeStreak(h, "2026-01-01").current).toBe(2);
  });
  it("ignores future days", () => {
    expect(computeStreak([act("2026-03-12")], "2026-03-10").current).toBe(0);
  });
});

describe("local day boundaries", () => {
  const original = process.env.TZ;
  afterEach(() => {
    process.env.TZ = original;
  });
  it("uses the device's time zone, not UTC", () => {
    const instant = new Date("2026-03-10T06:30:00Z");
    process.env.TZ = "America/Los_Angeles";
    expect(localDay(instant)).toBe("2026-03-09");
    process.env.TZ = "Asia/Tokyo";
    expect(localDay(instant)).toBe("2026-03-10");
  });
  it("switches day exactly at local midnight", () => {
    process.env.TZ = "America/New_York";
    expect(localDay(new Date(2026, 2, 9, 23, 59, 59))).toBe("2026-03-09");
    expect(localDay(new Date(2026, 2, 10, 0, 0, 0))).toBe("2026-03-10");
  });
});

describe("heatmap", () => {
  it("has 12 week columns ending today", () => {
    const cols = heatmap([act("2026-03-10", 30)], "2026-03-10");
    expect(cols).toHaveLength(12);
    expect(cols.slice(0, 11).every((c) => c.length === 7)).toBe(true);
    const last = cols.at(-1)!;
    expect(last.at(-1)!.day).toBe("2026-03-10");
    expect(last.at(-1)!.level).toBe(4);
    expect(cols[0]![0]!.level).toBe(0);
  });
});
