import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { SUPPORTED_TYPES } from "../graders";
import { graders } from "../graders";
import { CourseSchema, LessonSchema, ProblemPoolSchema, type Step } from "./types";
import { widgetParams } from "./widgets";
import { keyLine, parsePoints } from "../graders/graphPlot";
import { initialSliders, parseAssignments } from "../graders/slider";
import { initialNumberLine, parseInequality } from "../graders/numberLine";

const dir = join(__dirname, "../../content");
const files = readdirSync(dir).filter((f) => f.endsWith(".json") && f !== "course.json");

describe("bundled content", () => {
  it("course.json parses", () => {
    CourseSchema.parse(JSON.parse(readFileSync(join(dir, "course.json"), "utf8")));
  });
  it.each(files)("%s is verified and uses only supported step types", (f) => {
    const lesson = LessonSchema.parse(JSON.parse(readFileSync(join(dir, f), "utf8")));
    expect(lesson.verified).toBe(true);
    for (const s of lesson.steps) {
      expect(SUPPORTED_TYPES).toContain(s.type);
      expectKeyAccepted(s);
    }
  });

  it("placement items cover every skill with a lesson, are verified, and grade their own keys as correct", () => {
    const course = CourseSchema.parse(JSON.parse(readFileSync(join(dir, "course.json"), "utf8")));
    const pool = ProblemPoolSchema.parse(JSON.parse(readFileSync(join(dir, "problems/placement.json"), "utf8")));
    expect(new Set(pool.problems.map((p) => p.skillId))).toEqual(new Set(course.skills.filter((s) => s.hasLesson).map((s) => s.id)));
    for (const p of pool.problems) {
      expect(p.verified, p.id).toBe(true);
      expect(SUPPORTED_TYPES).toContain(p.step.type);
      expectKeyAccepted(p.step);
    }
  });

  it("review problems cover every lesson skill at all four levels, and grade their own keys as correct", () => {
    const course = CourseSchema.parse(JSON.parse(readFileSync(join(dir, "course.json"), "utf8")));
    const pool = ProblemPoolSchema.parse(JSON.parse(readFileSync(join(dir, "problems/review.json"), "utf8")));
    for (const s of course.skills.filter((k) => k.hasLesson)) {
      expect(s.hasReview, s.id).toBe(true);
      const levels = new Set(pool.problems.filter((p) => p.skillId === s.id).map((p) => p.difficulty));
      expect([...levels].sort(), s.id).toEqual([1, 2, 3, 4]);
    }
    expect(new Set(pool.problems.map((p) => p.id)).size).toBe(pool.problems.length);
    for (const p of pool.problems) {
      expect(p.verified, p.id).toBe(true);
      expect(SUPPORTED_TYPES).toContain(p.step.type);
      expectKeyAccepted(p.step);
    }
  });
});

/** The app's own grader must accept the verified key (catches SymPy/TS syntax drift). */
function expectKeyAccepted(step: Step) {
  const grader = graders[step.type];
  if (!grader) return;
  const v = step.answer.value;
  if (step.type === "graphPlot" || step.type === "sliderExplore" || step.type === "numberLine") {
    expect(grader.grade(step, keyResponse(step) as never).correct, step.id).toBe(true);
    // The widget must not start on the answer.
    if (step.type === "sliderExplore") expect(grader.grade(step, initialSliders(step) as never).correct, step.id).toBe(false);
    if (step.type === "numberLine") expect(grader.grade(step, initialNumberLine(step) as never).correct, step.id).toBe(false);
    return;
  }
  const response =
    step.type === "expressionInput"
      ? sympyToLatex(v)
      : step.type === "numericInput"
        ? v
        : step.type === "orderSteps" || step.type === "matchPairs" || step.type === "fillBlanks"
          ? v.split(",").map(Number)
          : [Number(v)];
  expect(grader.grade(step, response as never).correct, step.id).toBe(true);
}

/** Good enough for keys like "(12 - 3*x)/2" and "-2*x/3 + 2": the math field's LaTeX parser reads these. */
function sympyToLatex(s: string): string {
  return s.replace(/sqrt\((\d+)\)/g, "\\sqrt{$1}").replace(/\*\*(\d+)/g, "^{$1}").replace(/\*\*/g, "^").replace(/\*/g, "\\cdot ");
}

function keyResponse(step: Step): unknown {
  const v = step.answer.value;
  if (step.type === "sliderExplore") return parseAssignments(v);
  if (step.type === "numberLine") {
    const k = parseInequality(v, widgetParams(step, "numberLine").variable);
    const pts = [];
    if (Number.isFinite(k.lo)) pts.push({ at: k.lo, closed: k.loClosed });
    if (Number.isFinite(k.hi)) pts.push({ at: k.hi, closed: k.hiClosed });
    return { points: pts, dir: Number.isFinite(k.lo) ? "right" : "left" };
  }
  if (widgetParams(step, "graphPlot").mode === "line") {
    const { m, b } = keyLine(step);
    return [[0, b], [1, m + b]];
  }
  return parsePoints(v);
}
