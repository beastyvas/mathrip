import { describe, expect, it } from "vitest";
import { numbersMatch, parseNumber } from "./numbers";

describe("parseNumber", () => {
  it.each([
    ["7", 7],
    ["-7", -7],
    ["\u22127", -7],
    ["0.75", 0.75],
    [".5", 0.5],
    ["3/4", 0.75],
    ["-3/4", -0.75],
    ["6 / 8", 0.75],
    ["1 1/2", 1.5],
    ["-2 1/4", -2.25],
    ["1,250", 1250],
    ["+3", 3],
  ])("parses %s", (raw, want) => {
    expect(parseNumber(raw)).toBeCloseTo(want, 12);
  });

  it.each(["", "abc", "1/0", "3//4", "x", "1.2.3", "--4"])("rejects %j", (raw) => {
    expect(parseNumber(raw)).toBeNull();
  });
});

describe("numbersMatch", () => {
  it("is exact-ish without tolerance", () => {
    expect(numbersMatch(0.1 + 0.2, 0.3, null)).toBe(true);
    expect(numbersMatch(0.33, 1 / 3, null)).toBe(false);
  });
  it("uses absolute tolerance when given", () => {
    expect(numbersMatch(0.33, 1 / 3, 0.01)).toBe(true);
    expect(numbersMatch(0.3, 1 / 3, 0.01)).toBe(false);
  });
});
