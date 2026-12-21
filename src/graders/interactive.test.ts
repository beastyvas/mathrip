import { describe, expect, it } from "vitest";
import { graphPlotGrader, keyLine, lineThrough, parsePoints, snapTo } from "./graphPlot";
import { blanksGrader, blankCount, matchGrader } from "./match";
import { initialNumberLine, numberLineGrader, parseInequality, responseInterval } from "./numberLine";
import { fillTex, initialSliders, parseAssignments, sliderGrader } from "./slider";
import { makeStep } from "./testing";

const widget = (kind: string, params: object) => ({ kind, params: JSON.stringify(params) });
const view = { x: [-5, 5] as [number, number], y: [-5, 5] as [number, number] };

describe("graphPlot", () => {
  const pts = makeStep({
    type: "graphPlot",
    widget: widget("graphPlot", { mode: "points", view, count: 1 }),
    answer: { kind: "point", value: "(2, 3)", tolerance: null, sympy: null },
  });
  it("parses and snaps points", () => {
    expect(parsePoints("(2, 3); (-1, 1/2)")).toEqual([[2, 3], [-1, 0.5]]);
    expect(snapTo(2.4, 1)).toBe(2);
    expect(snapTo(-0.26, 0.5)).toBe(-0.5);
  });
  it("needs the right number of points", () => {
    expect(graphPlotGrader.canCheck(pts, [])).toBe(false);
    expect(graphPlotGrader.canCheck(pts, [[1, 1]])).toBe(true);
  });
  it("grades a placed point and spots swapped coordinates", () => {
    expect(graphPlotGrader.grade(pts, [[2, 3]]).correct).toBe(true);
    const r = graphPlotGrader.grade(pts, [[3, 2]]);
    expect(r.correct).toBe(false);
    expect(r.feedback).toMatch(/Swapped/);
  });
  it("accepts several points in any order", () => {
    const two = makeStep({
      type: "graphPlot",
      widget: widget("graphPlot", { mode: "points", view, count: 2 }),
      answer: { kind: "point", value: "(0, 1); (1, 3)", tolerance: null, sympy: null },
    });
    expect(graphPlotGrader.grade(two, [[1, 3], [0, 1]]).correct).toBe(true);
    expect(graphPlotGrader.grade(two, [[1, 3], [0, 2]]).feedback).toMatch(/1 of 2/);
  });
  it("grades a dragged line by slope and intercept", () => {
    const line = makeStep({
      type: "graphPlot",
      widget: widget("graphPlot", { mode: "line", view }),
      answer: { kind: "expression", value: "2*x - 1", tolerance: null, sympy: null },
    });
    expect(keyLine(line)).toEqual({ m: 2, b: -1 });
    expect(lineThrough([0, 1], [0, 3])).toBeNull();
    expect(graphPlotGrader.canCheck(line, [[1, 1], [1, 4]])).toBe(false);
    expect(graphPlotGrader.grade(line, [[1, 1], [3, 5]]).correct).toBe(true);
    expect(graphPlotGrader.grade(line, [[0, 0], [1, 2]]).feedback).toMatch(/Right steepness/);
    expect(graphPlotGrader.grade(line, [[0, -1], [1, 2]]).feedback).toMatch(/right place/);
  });
});

describe("sliderExplore", () => {
  const step = makeStep({
    type: "sliderExplore",
    widget: widget("sliderExplore", {
      f: "a*x + b",
      tex: "y = ax + b",
      sliders: [
        { name: "a", min: -3, max: 3, step: 1, start: 0 },
        { name: "b", min: -5, max: 5, step: 1, start: 0 },
      ],
      view,
      targets: [[0, 1], [2, 5]],
    }),
    answer: { kind: "set", value: "a=2, b=1", tolerance: null, sympy: null },
  });
  it("starts at the sliders' start values", () => {
    expect(initialSliders(step)).toEqual({ a: 0, b: 0 });
    expect(parseAssignments("a=-1/2, b=3")).toEqual({ a: -0.5, b: 3 });
  });
  it("writes the function with the slider values in", () => {
    expect(fillTex("y = {a}x + {b}", { a: 2, b: -1 })).toBe("y = 2x - 1");
    expect(fillTex("y = {a}x + {b}", { a: 1, b: 0 })).toBe("y = x");
    expect(fillTex("y = {a}(x - {h})^2", { a: -1, h: 3 })).toBe("y = -(x - 3)^2");
  });
  it("grades within half a slider step", () => {
    expect(sliderGrader.grade(step, { a: 2, b: 1 }).correct).toBe(true);
    expect(sliderGrader.grade(step, { a: 2, b: 0 }).feedback).toMatch(/\$b\$ still needs/);
    expect(sliderGrader.grade(step, { a: 0, b: 0 }).feedback).toMatch(/below the ring/);
  });
});

describe("numberLine", () => {
  const step = (value: string, markers: 1 | 2 = 1) =>
    makeStep({
      type: "numberLine",
      widget: widget("numberLine", { min: -10, max: 10, step: 1, markers }),
      answer: { kind: "set", value, tolerance: null, sympy: null },
    });
  it("reads inequalities written either way round", () => {
    expect(parseInequality("x > 3")).toEqual({ lo: 3, loClosed: false, hi: Infinity, hiClosed: false });
    expect(parseInequality("3 >= x")).toEqual({ lo: -Infinity, loClosed: false, hi: 3, hiClosed: true });
    expect(parseInequality("-2 < x <= 4")).toEqual({ lo: -2, loClosed: false, hi: 4, hiClosed: true });
  });
  it("grades the dot, its fill and the shading", () => {
    const s = step("x <= -1");
    expect(numberLineGrader.grade(s, { points: [{ at: -1, closed: true }], dir: "left" }).correct).toBe(true);
    expect(numberLineGrader.grade(s, { points: [{ at: -1, closed: false }], dir: "left" }).feedback).toMatch(/closed/);
    expect(numberLineGrader.grade(s, { points: [{ at: -1, closed: true }], dir: "right" }).feedback).toMatch(/other way/);
  });
  it("grades an interval with two markers in either order", () => {
    const s = step("-2 < x <= 4", 2);
    const r = { points: [{ at: 4, closed: true }, { at: -2, closed: false }], dir: "right" as const };
    expect(responseInterval(r)).toEqual({ lo: -2, loClosed: false, hi: 4, hiClosed: true });
    expect(numberLineGrader.grade(s, r).correct).toBe(true);
  });
  it("never starts on the answer", () => {
    for (const v of ["x > 0", "x < 0", "x >= 2", "-5 < x < 5"]) {
      const s = step(v, v.split("<").length > 2 ? 2 : 1);
      expect(numberLineGrader.grade(s, initialNumberLine(s)).correct, v).toBe(false);
    }
  });
});

describe("matchPairs and fillBlanks", () => {
  it("counts matching pairs", () => {
    const s = makeStep({
      type: "matchPairs",
      widget: widget("matchPairs", { left: ["a", "b", "c"], right: ["C", "A", "B"] }),
      answer: { kind: "sequence", value: "1,2,0", tolerance: null, sympy: null },
    });
    expect(matchGrader.canCheck(s, [1, 2, -1])).toBe(false);
    expect(matchGrader.grade(s, [1, 2, 0]).correct).toBe(true);
    expect(matchGrader.grade(s, [1, 0, 2]).feedback).toMatch(/1 of 3/);
  });
  it("fills blanks by token text, so duplicate tokens are interchangeable", () => {
    const s = makeStep({
      type: "fillBlanks",
      widget: widget("fillBlanks", { template: "$2(x + 3) =$ [] $x +$ []", tokens: ["2", "6", "3", "2"] }),
      answer: { kind: "sequence", value: "0,1", tolerance: null, sympy: null },
    });
    expect(blankCount(s)).toBe(2);
    expect(blanksGrader.canCheck(s, [0, -1])).toBe(false);
    expect(blanksGrader.grade(s, [3, 1]).correct).toBe(true);
    expect(blanksGrader.grade(s, [2, 1]).feedback).toMatch(/1 of 2/);
  });
});
