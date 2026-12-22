import { describe, expect, it } from "vitest";
import type { Course } from "../content/types";
import { skillsInClosedUnits, unitGates } from "./gating";

const course: Course = {
  courses: [{ id: "c", title: "C" }],
  units: [
    { id: "u1", course: "c", title: "U1", skills: ["a", "b"] },
    { id: "u2", course: "c", title: "U2", skills: ["c", "d"] },
  ],
  skills: [
    { id: "a", name: "a", prerequisites: [], hasLesson: true },
    { id: "b", name: "b", prerequisites: ["a"], hasLesson: true },
    { id: "c", name: "c", prerequisites: ["a", "b"], hasLesson: true },
    { id: "d", name: "d", prerequisites: ["c"], hasLesson: true },
  ],
};
const base = { course, placed: new Set<string>(), unitReviewBest: new Map<string, number>(), hasPool: () => true };

describe("unitGates", () => {
  it("opens the first unit and closes the next until prerequisites are mastered", () => {
    const g = unitGates({ ...base, mastery: new Map([["a", 0.9], ["b", 0.8]]) });
    expect(g.get("u1")!.open).toBe(true);
    expect(g.get("u2")!.open).toBe(false);
    expect(g.get("u2")!.prerequisites).toEqual(["a", "b"]);
    expect(g.get("u2")!.missing).toEqual(["b"]);
    expect([...skillsInClosedUnits(course, g)]).toEqual(["c", "d"]);
  });
  it("opens at exactly 0.85 mastery", () => {
    const g = unitGates({ ...base, mastery: new Map([["a", 0.85], ["b", 0.85]]) });
    expect(g.get("u2")!.open).toBe(true);
  });
  it("opens when the previous unit review is passed at 85%", () => {
    expect(unitGates({ ...base, mastery: new Map(), unitReviewBest: new Map([["u1", 0.84]]) }).get("u2")!.open).toBe(false);
    expect(unitGates({ ...base, mastery: new Map(), unitReviewBest: new Map([["u1", 0.85]]) }).get("u2")!.open).toBe(true);
  });
  it("counts placed skills as mastered", () => {
    expect(unitGates({ ...base, mastery: new Map(), placed: new Set(["a", "b"]) }).get("u2")!.open).toBe(true);
  });
  it("doesn't block on skills that have no problems to practise", () => {
    expect(unitGates({ ...base, mastery: new Map([["a", 1]]), hasPool: (id) => id !== "b" }).get("u2")!.open).toBe(true);
  });
});
