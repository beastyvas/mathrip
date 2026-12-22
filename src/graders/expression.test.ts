import { describe, expect, it } from "vitest";
import { equivalent, expressionGrader, formIssue, hasForm, parseLatex } from "./expression";
import { latexToNumberText, parseNumber } from "./numbers";
import { parseSympy } from "./sympyParse";
import { makeStep } from "./testing";

const eq = (latex: string, key: string) => equivalent(parseLatex(latex)!, parseSympy(key));

describe("parseSympy", () => {
  it("parses operators, powers and functions", () => {
    expect(parseSympy("2*x + 6")).toEqual(["Add", ["Multiply", 2, "x"], 6]);
    expect(parseSympy("(x+1)**2")).toEqual(["Power", ["Add", "x", 1], 2]);
    expect(parseSympy("-x^2")).toEqual(["Negate", ["Power", "x", 2]]);
    expect(parseSympy("sqrt(2)/2")).toEqual(["Divide", ["Sqrt", 2], 2]);
    expect(parseSympy("2(x+3)")).toEqual(["Multiply", 2, ["Add", "x", 3]]);
    expect(parseSympy("Rational(1, 2)")).toEqual(["Divide", 1, 2]);
  });
  it("rejects what it does not know", () => {
    expect(() => parseSympy("foo(x)")).toThrow();
    expect(() => parseSympy("x +")).toThrow();
  });
});

describe("equivalence", () => {
  it("accepts equivalent forms", () => {
    expect(eq("(x+1)^2", "x**2 + 2*x + 1")).toBe(true);
    expect(eq("2(x+3)", "2*x + 6")).toBe(true);
    expect(eq("\\sin^2x+\\cos^2x", "1")).toBe(true);
    expect(eq("\\frac{1}{2}", "0.5")).toBe(true);
    expect(eq("\\frac{x^2-1}{x-1}", "x + 1")).toBe(true);
    expect(eq("\\sqrt{x^2}", "Abs(x)")).toBe(true);
    expect(eq("\\sqrt[3]{-8}", "-2")).toBe(true);
    expect(eq("\\pi r^2", "pi*r**2")).toBe(true);
    expect(eq("\\left|x-3\\right|", "Abs(x - 3)")).toBe(true);
    expect(eq("\\exponentialE^{x}", "exp(x)")).toBe(true);
    expect(eq("2\\frac{1}{2}", "5/2")).toBe(true);
    expect(eq("\\frac{x}{2}y", "x*y/2")).toBe(true);
  });
  it("rejects non-equivalent forms", () => {
    expect(eq("x^2+1", "(x+1)**2")).toBe(false);
    expect(eq("2x+3", "2*x + 6")).toBe(false);
    expect(eq("x+3", "2*x + 6")).toBe(false);
    expect(eq("\\frac{1}{3}", "0.33")).toBe(false);
    expect(eq("y+1", "x + 1")).toBe(false);
    expect(eq("\\sin x", "cos(x)")).toBe(false);
  });
});

describe("required forms", () => {
  it("checks factored, expanded and simplified structurally", () => {
    expect(hasForm("(x+1)(x-1)", "factored", "(x+1)*(x-1)")).toBe(true);
    expect(hasForm("x^2-1", "factored", "(x+1)*(x-1)")).toBe(false);
    expect(hasForm("x^2+2x+1", "expanded", "x**2+2*x+1")).toBe(true);
    expect(hasForm("(x+1)^2", "expanded", "x**2+2*x+1")).toBe(false);
    expect(hasForm("2x+6", "simplified", "2*x + 6")).toBe(true);
    expect(hasForm("2x+3+3", "simplified", "2*x + 6")).toBe(false);
  });

  it("asks for full factoring, combined terms and positive exponents", () => {
    const tri = "(x + 2)*(x + 3)";
    expect(hasForm("(x+3)(x+2)", "factored", tri)).toBe(true);
    expect(hasForm("x(x+5)+6", "factored", tri)).toBe(false);
    expect(hasForm("(x+4)^{2}", "factored", "(x + 4)**2")).toBe(true);
    expect(hasForm("(x+4)(x+4)", "factored", "(x + 4)**2")).toBe(true);
    // Common factors have to come all the way out.
    expect(hasForm("3x(2x+3)", "factored", "3*x*(2*x + 3)")).toBe(true);
    expect(hasForm("3(2x^{2}+3x)", "factored", "3*x*(2*x + 3)")).toBe(false);
    expect(hasForm("x(6x+9)", "factored", "3*x*(2*x + 3)")).toBe(false);
    expect(hasForm("-3x(-2x-3)", "factored", "3*x*(2*x + 3)")).toBe(true);
    expect(hasForm("x^{2}(x-7)", "factored", "x**2*(x - 7)")).toBe(true);
    expect(hasForm("x(x^{2}-7x)", "factored", "x**2*(x - 7)")).toBe(false);
    // Expanded also means combined.
    expect(hasForm("x^{2}+5x+6", "expanded", "x**2 + 5*x + 6")).toBe(true);
    expect(hasForm("x^{2}+3x+2x+6", "expanded", "x**2 + 5*x + 6")).toBe(false);
    expect(hasForm("(x+2)(x+3)", "expanded", "x**2 + 5*x + 6")).toBe(false);
    expect(hasForm("(x+3)^{2}", "expanded", "x**2 + 6*x + 9")).toBe(false);
    expect(hasForm("(3x^{2}+2x)-(x^{2}-x)", "expanded", "2*x**2 + 3*x")).toBe(false);
    // Powers: not the question typed back in, and no negative exponents.
    expect(hasForm("x^{7}", "simplified", "x**7")).toBe(true);
    expect(hasForm("x^{3}x^{4}", "simplified", "x**7")).toBe(false);
    expect(hasForm("\\frac{1}{x^{3}}", "positive", "1/x**3")).toBe(true);
    expect(hasForm("x^{-3}", "positive", "1/x**3")).toBe(false);
  });
});

describe("expressionGrader", () => {
  const step = makeStep({
    type: "expressionInput",
    answer: { kind: "expression", value: "2*x + 6", tolerance: null, sympy: "expand(2*(x+3))" },
    commonWrongAnswers: [{ value: "2*x + 3", feedback: "Multiply the 3 by 2 as well." }],
    widget: { kind: "form", params: JSON.stringify({ form: "expanded" }) },
  });
  it("grades right, wrong-path and generic wrong answers", () => {
    expect(expressionGrader.grade(step, "6+2x").correct).toBe(true);
    const wp = expressionGrader.grade(step, "2x+3");
    expect(wp).toEqual({ correct: false, feedback: "Multiply the 3 by 2 as well.", specific: true });
    expect(expressionGrader.grade(step, "5x").feedback).toBe("generic no");
  });
  it("asks for the required form when the value is right", () => {
    const r = expressionGrader.grade(step, "2(x+3)");
    expect(r.correct).toBe(false);
    expect(r.feedback).toMatch(/expanded form/);
  });
  it("cannot check empty or broken input", () => {
    expect(expressionGrader.canCheck(step, "")).toBe(false);
    expect(expressionGrader.canCheck(step, "x+")).toBe(false);
    expect(expressionGrader.canCheck(step, "x+1")).toBe(true);
  });
});

describe("latexToNumberText", () => {
  it.each([
    ["8", 8],
    ["-\\frac{3}{4}", -0.75],
    ["\\frac34", 0.75],
    ["2\\frac{1}{2}", 2.5],
    ["-2\\frac{1}{2}", -2.5],
    ["0.25", 0.25],
    ["\\left(-5\\right)", null],
    ["2+6", null],
    ["3\\times4", null],
  ])("%s", (latex, want) => {
    expect(parseNumber(latexToNumberText(latex))).toBe(want);
  });
});

describe("vertex form", () => {
  const issue = (latex: string) => formIssue(latex, "vertex", "(x + 4)**2 - 6");
  it("wants x written once", () => {
    expect(issue("(x+4)^2-6")).toBeNull();
    expect(issue("-2(x-1)^2+3")).toBeNull();
    expect(issue("x^2+8x+10")).toMatch(/vertex form/);
    expect(issue("(x+4)(x+4)-6")).toMatch(/vertex form/);
  });
});

describe("answers with square roots", () => {
  const same = (latex: string, sympy: string) => equivalent(parseLatex(latex)!, parseSympy(sympy));
  it("reads what the keypad's root key makes", () => {
    expect(same("2+\\sqrt{5}", "2 + sqrt(5)")).toBe(true);
    expect(same("2+\\sqrt5", "2 + sqrt(5)")).toBe(true);
    expect(same("\\frac{-3+\\sqrt{5}}{2}", "(-3 + sqrt(5))/2")).toBe(true);
    expect(same("-\\frac32+\\frac{\\sqrt5}{2}", "(-3 + sqrt(5))/2")).toBe(true);
  });
  it("tells the two roots, and a rounded decimal, apart", () => {
    expect(same("2-\\sqrt{5}", "2 + sqrt(5)")).toBe(false);
    expect(same("4.236", "2 + sqrt(5)")).toBe(false);
    expect(same("-3+\\frac{\\sqrt{5}}{2}", "(-3 + sqrt(5))/2")).toBe(false);
  });
});
