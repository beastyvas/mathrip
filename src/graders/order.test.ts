import { describe, expect, it } from "vitest";
import { initialOrder, orderGrader } from "./order";
import { makeStep } from "./testing";

const choices = ["a", "b", "c"].map((text) => ({ text, isCorrect: false, feedback: "" }));

describe("orderGrader", () => {
  const step = makeStep({ type: "orderSteps", choices, answer: { kind: "sequence", value: "2,0,1", tolerance: null, sympy: null } });
  it("accepts only the exact order", () => {
    expect(orderGrader.grade(step, [2, 0, 1]).correct).toBe(true);
    const r = orderGrader.grade(step, [2, 1, 0]);
    expect(r.correct).toBe(false);
    expect(r.feedback).toMatch(/1 of 3 are in the right place/);
  });
  it("needs every item placed", () => {
    expect(orderGrader.canCheck(step, null)).toBe(false);
    expect(orderGrader.canCheck(step, [0, 1])).toBe(false);
    expect(orderGrader.canCheck(step, [0, 1, 2])).toBe(true);
  });
  it("never starts already solved", () => {
    expect(initialOrder(step)).toEqual([0, 1, 2]);
    const sorted = makeStep({ type: "orderSteps", choices, answer: { kind: "sequence", value: "0,1,2", tolerance: null, sympy: null } });
    expect(initialOrder(sorted)).toEqual([1, 2, 0]);
  });
});
