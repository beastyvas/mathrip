import { describe, expect, it } from "vitest";
import type { Problem, Skill } from "../content/types";
import {
  buildSession,
  buildUnitReview,
  dueSkills,
  insertRemediation,
  interleave,
  isInterleaved,
  perSkill,
  pickProblems,
  remediationTarget,
  rng,
  UNIT_REVIEW_SIZE,
} from "./review";

const prob = (skillId: string, difficulty: number, i: number): Problem =>
  ({ id: `${skillId}-${difficulty}-${i}`, skillId, difficulty, verified: true, step: {} }) as unknown as Problem;
const pool = ["a", "b", "c"].flatMap((s) => [1, 2, 3, 4].flatMap((d) => [0, 1, 2].map((i) => prob(s, d, i))));

describe("pickProblems", () => {
  it("prefers the learner's level, then easier neighbours", () => {
    const got = pickProblems(pool, "a", 2, 4, rng(1));
    expect(got.slice(0, 3).every((p) => p.difficulty === 2)).toBe(true);
    expect(got[3]!.difficulty).toBe(1);
  });
  it("only picks the requested skill and pushes recent ids last", () => {
    const recent = new Set(["a-3-0", "a-3-1"]);
    const got = pickProblems(pool, "a", 3, 2, rng(2), recent);
    expect(got.every((p) => p.skillId === "a")).toBe(true);
    expect(got.map((p) => p.id)).toContain("a-3-2");
    expect(got.filter((p) => recent.has(p.id)).length).toBeLessThanOrEqual(1);
  });
  it("clamps to the levels that exist", () => {
    expect(pickProblems(pool, "a", 5, 3, rng(3)).every((p) => p.difficulty === 4)).toBe(true);
  });
});

describe("interleave", () => {
  it("never puts the same skill twice in a row when possible", () => {
    for (let seed = 0; seed < 50; seed++) {
      const r = rng(seed);
      const sizes = [1 + Math.floor(r() * 3), 1 + Math.floor(r() * 3), 1 + Math.floor(r() * 3)];
      const groups = sizes.map((n, g) => Array.from({ length: n }, (_, i) => ({ skillId: `s${g}`, i })));
      const out = interleave(groups);
      expect(out).toHaveLength(sizes.reduce((x, y) => x + y));
      const max = Math.max(...sizes);
      if (max <= out.length - max + 1) expect(isInterleaved(out)).toBe(true);
    }
  });
  it("keeps every item", () => {
    const out = interleave([[{ skillId: "a" }, { skillId: "a" }], [{ skillId: "b" }]]);
    expect(out.map((x) => x.skillId)).toEqual(["a", "b", "a"]);
  });
});

describe("sessions", () => {
  const now = 1_000;
  const states = [
    { skillId: "a", due: 500, difficulty: 2 },
    { skillId: "b", due: 900, difficulty: 1 },
    { skillId: "c", due: 2_000, difficulty: 1 },
    { skillId: "z", due: 100, difficulty: 1 },
  ];
  const hasPool = (id: string) => id !== "z";
  it("takes due skills with problems, most overdue first", () => {
    expect(dueSkills(states, hasPool, now).map((s) => s.skillId)).toEqual(["a", "b"]);
  });
  it("caps due skills at 15", () => {
    const many = Array.from({ length: 20 }, (_, i) => ({ skillId: `s${i}`, due: i, difficulty: 1 }));
    expect(dueSkills(many, () => true, now)).toHaveLength(15);
  });
  it("uses 3 problems per skill for short sessions and 2 for long ones", () => {
    expect(perSkill(1)).toBe(3);
    expect(perSkill(4)).toBe(3);
    expect(perSkill(5)).toBe(2);
  });
  it("builds an interleaved session", () => {
    const s = buildSession(dueSkills(states, hasPool, now), pool, rng(4));
    expect(s).toHaveLength(6);
    expect(isInterleaved(s)).toBe(true);
  });
});

describe("remediation", () => {
  const skill: Skill = { id: "c", name: "c", prerequisites: ["a", "b", "x"], hasLesson: true };
  it("picks the prerequisite least likely remembered", () => {
    const r = new Map([["a", 0.9], ["b", 0.4]]);
    expect(remediationTarget(skill, (id) => id !== "x", (id) => r.get(id) ?? 0)).toBe("b");
  });
  it("returns null without practisable prerequisites", () => {
    expect(remediationTarget({ ...skill, prerequisites: ["x"] }, (id) => id !== "x", () => 0)).toBeNull();
  });
  it("inserts after the current item and keeps things interleaved", () => {
    const queue = [{ skillId: "c" }, { skillId: "d" }, { skillId: "c" }, { skillId: "d" }];
    const extra = [{ skillId: "b" }, { skillId: "b" }, { skillId: "b" }];
    const out = insertRemediation(queue, 1, extra);
    expect(out.slice(0, 2)).toEqual(queue.slice(0, 2));
    expect(out).toHaveLength(7);
    expect(isInterleaved(out)).toBe(true);
  });
});

describe("unit review", () => {
  it("mixes 12 problems across the unit's skills", () => {
    const s = buildUnitReview(["a", "b", "c", "nopool"], pool, () => 3, rng(5));
    expect(s).toHaveLength(UNIT_REVIEW_SIZE);
    expect(new Set(s.map((p) => p.skillId))).toEqual(new Set(["a", "b", "c"]));
    expect(isInterleaved(s)).toBe(true);
    expect(s.every((p) => p.difficulty >= 3)).toBe(true);
  });
  it("is empty without problems", () => {
    expect(buildUnitReview(["nopool"], pool, () => 1, rng(6))).toEqual([]);
  });
});
