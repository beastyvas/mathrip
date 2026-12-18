import { describe, expect, it } from "vitest";
import { choiceGrader, isMultiSelect } from "./choice";
import { makeStep } from "./testing";

const single = makeStep({
  type: "multipleChoice",
  choices: [
    { text: "A", isCorrect: false, feedback: "A is a trap" },
    { text: "B", isCorrect: true, feedback: "" },
    { text: "C", isCorrect: false, feedback: "" },
  ],
  answer: { kind: "choiceIndex", value: "1", tolerance: null, sympy: null },
});

const multi = makeStep({
  type: "multipleChoice",
  choices: [
    { text: "A", isCorrect: true, feedback: "" },
    { text: "B", isCorrect: false, feedback: "B is wrong" },
    { text: "C", isCorrect: true, feedback: "" },
  ],
  answer: { kind: "choiceIndex", value: "0,2", tolerance: null, sympy: null },
});

const tf = makeStep({
  type: "trueFalse",
  choices: [
    { text: "True", isCorrect: false, feedback: "Try a counterexample." },
    { text: "False", isCorrect: true, feedback: "" },
  ],
  answer: { kind: "choiceIndex", value: "1", tolerance: null, sympy: null },
});

describe("choiceGrader single-select", () => {
  it("grades the correct choice", () => {
    expect(choiceGrader.grade(single, [1])).toEqual({ correct: true, feedback: "yes", specific: false });
  });
  it("uses the picked choice's own feedback", () => {
    expect(choiceGrader.grade(single, [0])).toEqual({ correct: false, feedback: "A is a trap", specific: true });
  });
  it("falls back to generic feedback for a choice without its own", () => {
    expect(choiceGrader.grade(single, [2]).feedback).toBe("generic no");
  });
  it("needs a selection to check", () => {
    expect(choiceGrader.canCheck(single, [])).toBe(false);
    expect(choiceGrader.canCheck(single, null)).toBe(false);
  });
});

describe("choiceGrader multi-select", () => {
  it("detects multi-select steps", () => {
    expect(isMultiSelect(multi)).toBe(true);
    expect(isMultiSelect(single)).toBe(false);
  });
  it("requires exactly the correct set, in any order", () => {
    expect(choiceGrader.grade(multi, [2, 0]).correct).toBe(true);
    expect(choiceGrader.grade(multi, [0]).correct).toBe(false);
    expect(choiceGrader.grade(multi, [0, 1, 2]).correct).toBe(false);
  });
});

describe("choiceGrader trueFalse", () => {
  it("grades True/False", () => {
    expect(choiceGrader.grade(tf, [1]).correct).toBe(true);
    expect(choiceGrader.grade(tf, [0]).feedback).toBe("Try a counterexample.");
  });
});
