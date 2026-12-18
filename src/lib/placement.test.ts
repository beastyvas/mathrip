import { describe, expect, it } from "vitest";
import type { Skill } from "../content/types";
import { applyAnswer, descendants, initPlacement, MAX_QUESTIONS, nextSkill, placementResult } from "./placement";

const sk = (id: string, prerequisites: string[] = []): Skill => ({ id, name: id, prerequisites, hasLesson: true });
// A chain a -> b -> c -> d -> e with a side branch b -> x.
const skills = [sk("a"), sk("b", ["a"]), sk("c", ["b"]), sk("d", ["c"]), sk("e", ["d"]), sk("x", ["b"])];
const all = () => true;
const ans = (skillId: string, correct: boolean) => ({ skillId, itemId: `pl-${skillId}`, correct, skipped: false });

describe("placement", () => {
  it("starts in the middle of the graph", () => {
    expect(nextSkill(initPlacement(skills), skills, all)).toBe("c");
  });

  it("a right answer credits the prerequisites", () => {
    const s = applyAnswer(initPlacement(skills), skills, ans("c", true));
    expect(s.status).toMatchObject({ a: "known", b: "known", c: "known", d: "open", x: "open" });
  });

  it("a miss marks what builds on it", () => {
    const s = applyAnswer(initPlacement(skills), skills, ans("b", false));
    expect(s.status).toMatchObject({ a: "open", b: "unknown", c: "unknown", d: "unknown", e: "unknown", x: "unknown" });
    expect(descendants("b", skills)).toEqual(new Set(["c", "x", "d", "e"]));
  });

  it("a direct answer overrides an earlier inference", () => {
    let s = applyAnswer(initPlacement(skills), skills, ans("c", true));
    s = applyAnswer(s, skills, ans("a", false));
    expect(s.status.a).toBe("unknown");
    expect(s.status.b).toBe("known");
  });

  it("runs to completion and finds the frontier", () => {
    // A learner who knows a, b, x but not c onward.
    const knows = new Set(["a", "b", "x"]);
    let s = initPlacement(skills);
    let asked = 0;
    for (let id = nextSkill(s, skills, all); id; id = nextSkill(s, skills, all)) {
      s = applyAnswer(s, skills, ans(id, knows.has(id)));
      asked++;
    }
    expect(asked).toBeLessThan(skills.length);
    const r = placementResult(s, skills);
    expect(r.known).toEqual(["a", "b", "x"]);
    expect(r.startAt).toBe("c");
  });

  it("stops at the question cap and treats the rest as not known", () => {
    const many = Array.from({ length: 40 }, (_, i) => sk(`s${i}`));
    let s = initPlacement(many);
    for (let i = 0; i < MAX_QUESTIONS; i++) s = applyAnswer(s, many, ans(nextSkill(s, many, all)!, true));
    expect(nextSkill(s, many, all)).toBeNull();
    expect(placementResult(s, many).unknown.length).toBe(40 - MAX_QUESTIONS);
  });
});
