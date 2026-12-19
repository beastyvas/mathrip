import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { SUPPORTED_TYPES } from "../graders";
import { graders } from "../graders";
import { CourseSchema, LessonSchema, ProblemPoolSchema, type Step } from "./types";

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

  it("placement items cover every skill, are verified, and grade their own keys as correct", () => {
    const course = CourseSchema.parse(JSON.parse(readFileSync(join(dir, "course.json"), "utf8")));
    const pool = ProblemPoolSchema.parse(JSON.parse(readFileSync(join(dir, "problems/placement.json"), "utf8")));
    expect(new Set(pool.problems.map((p) => p.skillId))).toEqual(new Set(course.skills.map((s) => s.id)));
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
  const response =
    step.type === "expressionInput"
      ? sympyToLatex(v)
      : step.type === "numericInput"
        ? v
        : step.type === "orderSteps"
          ? v.split(",").map(Number)
          : [Number(v)];
  expect(grader.grade(step, response as never).correct, step.id).toBe(true);
}

/** Good enough for keys like "(12 - 3*x)/2" and "-2*x/3 + 2": the math field's LaTeX parser reads these. */
function sympyToLatex(s: string): string {
  return s.replace(/\*\*/g, "^").replace(/\*/g, "\\cdot ");
}
