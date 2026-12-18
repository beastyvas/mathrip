import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { SUPPORTED_TYPES } from "../graders";
import { CourseSchema, LessonSchema } from "./types";

const dir = join(__dirname, "../../content");
const files = readdirSync(dir).filter((f) => f.endsWith(".json") && f !== "course.json");

describe("bundled content", () => {
  it("course.json parses", () => {
    CourseSchema.parse(JSON.parse(readFileSync(join(dir, "course.json"), "utf8")));
  });
  it.each(files)("%s is verified and uses only supported step types", (f) => {
    const lesson = LessonSchema.parse(JSON.parse(readFileSync(join(dir, f), "utf8")));
    expect(lesson.verified).toBe(true);
    for (const s of lesson.steps) expect(SUPPORTED_TYPES).toContain(s.type);
  });
});
