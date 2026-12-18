import { describe, expect, it } from "vitest";
import { numericGrader } from "./numeric";
import { makeStep } from "./testing";

const step = makeStep({
  answer: { kind: "number", value: "5/6", tolerance: null, sympy: null },
  commonWrongAnswers: [
    { value: "3/9", feedback: "added straight across" },
    { value: "0.5", feedback: "used the wrong numerator" },
  ],
});

describe("numericGrader", () => {
  it("accepts equivalent forms of the key", () => {
    for (const r of ["5/6", "10/12", "0.8333333333333334"]) {
      expect(numericGrader.grade(step, r).correct).toBe(true);
    }
  });
  it("rejects a rounded decimal when no tolerance is set", () => {
    expect(numericGrader.grade(step, "0.83").correct).toBe(false);
  });
  it("matches a common wrong answer first, in any equivalent form", () => {
    expect(numericGrader.grade(step, "1/3")).toEqual({ correct: false, feedback: "added straight across", specific: true });
    expect(numericGrader.grade(step, "1/2").feedback).toBe("used the wrong numerator");
  });
  it("falls back to generic feedback", () => {
    expect(numericGrader.grade(step, "7")).toEqual({ correct: false, feedback: "generic no", specific: false });
  });
  it("honours tolerance", () => {
    const t = makeStep({ answer: { kind: "number", value: "3.14159", tolerance: 0.01, sympy: null } });
    expect(numericGrader.grade(t, "3.14").correct).toBe(true);
    expect(numericGrader.grade(t, "3.1").correct).toBe(false);
  });
  it("only allows checking parseable input", () => {
    expect(numericGrader.canCheck(step, "")).toBe(false);
    expect(numericGrader.canCheck(step, "-")).toBe(false);
    expect(numericGrader.canCheck(step, "-2")).toBe(true);
  });
});
